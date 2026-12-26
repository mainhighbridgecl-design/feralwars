"""Clips del Bisonte Blindado: esperas, paseos y emociones. Los ataques están en bisonte_ataques.py y bisonte_ataques2.py."""
import math
import numpy as np
from marcial import *
import bisonte_cuerpo as L
from bisonte_cuerpo import esc, ESC, MANGO, MANGOD, PUNO, NADA, NADAP, CINTO, FUNDA, PUESTO
from bisonte_fx import *
from bisonte_ataques import DOS as A_DOS, MLADO, bis, GDIA, FRENTE, SALTITO, ESCONDE, ASOMA, MANDA, une_k, grito, vapor_, FIN, BOCARRIBA, BOCABAJO

CLIPS, MARCAS = {}, {}
def clip(nombre, T, marcas=(), base=None):
    def dec(f): CLIPS[nombre] = (T, f, base); MARCAS[nombre] = tuple(marcas); return f
    return dec

# ------------------------------------------------------------------------------ manos y posturas de siempre
def ld(l, q): return ref(l, q)
def lado(l, x=.515, y=.610, z=.090, pose='suave'): return ld(l, mano((x, y, z), 'raiz', (.08, -1, .22), (-1, 0, .1), pose, codo=(.8, -.2, -.7)))
def cara_(l, x=.205, y=1.150, z=.470, d=(-.35, .90, .25), n=(-.7, 0, -.6), pose='suave'): return ld(l, mano((x, y, z), 'Cabeza', d, n, pose, codo=(1, -.7, .1)))
def ojos_(l): return ld(l, mano((.105, 1.255, .570), 'Cabeza', (-.75, .60, -.1), (0, 0, -1), 'plana', codo=(1, -.5, .2)))
def venia(l='D'): return ld(l, mano((.285, 1.330, .400), 'Cabeza', (-.70, .55, .30), (0, -.45, .65), 'plana', codo=(1, .1, .1)))
def cintura(l): return ld(l, mano((.360, .720, .120), 'Cadera', (-.35, -.80, .30), (-1, 0, 0), 'suave', codo=(1, -.1, -.5)))
def piso_(x, z, yaw=0, y=0, g=None, s=1.0, arco=0.0): return lugar('piso', (x, y, z), g or (0, yaw, 0), s, arco=arco)
PLANTADO = piso_(-.98, .08, y=.618, g=(-7, -8, 0))          # el escudo clavado en el piso, para tener las dos manos libres
PARADO = dict(raiz=(0, 0, 0), gir=(0, 0, 0), cad=(0, -.015, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(3, 0, 0), tw=0.0, cab=(2, 0, 0), pD=pie(.205, .015, 14), pI=pie(-.205, .015, -14), escudo=PLANTADO, mD=lado('D'), mI=lado('I'), fundaD=None, fundaI=None)
DE_LADO = esc(-.660, .640, .300, -2, -22, 0)
DESC = dict(PARADO, escudo=DE_LADO, mI=MLADO)          # descanso: el escudo apoyado al costado y los pompones puestos
SENTADO = dict(raiz=(0, -.455, -.05), cad=(0, 0, 0), cadg=(-5, 0, 0), pec=(9, 0, 0), pD=pie(.275, .330, 26, -24), pI=pie(-.275, .330, -26, -24))
BANCO = dict(raiz=(0, -.300, -.10), cad=(0, 0, 0), cadg=(-2, 0, 0), pec=(7, 0, 0), pD=pie(.230, .235, 16), pI=pie(-.230, .235, -16))
EN_TRONCO = piso_(0, -.140, y=.100)
def ojos(t, *K):
    """Miradas que saltan de un punto a otro."""
    v = K[0][1]
    for a, b in zip(K, K[1:]):
        if t >= b[0]: u = lim((t - b[0])/.07); v = tuple(np.array(a[1], float)*(1 - u) + np.array(b[1], float)*u)
    return v
def huele(t0, t1): return [(t0, dict(nariz=1), 's', .08), (t1, dict(nariz=1)), (t1 + .1, dict(nariz=0), 's', .1)]
def llora_(t0, t1): return [(t0, dict(agua=1), 's', .3), (t1, dict(agua=0), 's', .2)]
def orejas(a, b=None): return dict(ore=(a, b or a))
BO = dict(sube=(150, 0), aplaude=(20, 95), apunta=(25, 95), baja=(0, 0), casco=(128, 60))          # los bracitos de Bolita

# ============================================================================== estar y moverse
@clip('Idle_loop', 5.6, base=DESC)
def _(M):
    T = 5.6
    def ex(t, q):
        a = TAU*t/T; r = TAU*t/2.8; m = ojos(t, (0, (0, 0)), (1.2, (-18, 1)), (2.2, (16, 0)), (3.1, (0, -10)), (4.0, (0, 0))); rum = pulso(t, .15, .3, 3.5, 3.7)*(.5 + .5*math.sin(TAU*t/.70)); bu = pulso(t, 4.15, 4.25, 4.55, 4.75); o = pulso(t, 1.6, 1.66, 1.8, 1.9) + pulso(t, 2.0, 2.06, 2.2, 2.3); o2 = pulso(t, 4.8, 4.86, 5.0, 5.1)
        return {'mira': m, 'boca': 5.5*rum, 'comis': (.22*math.sin(TAU*t/.70)*pulso(t, .15, .3, 3.5, 3.7) + .3*pulso(t, 4.6, 4.8, 5.3, 5.5), .22*math.sin(TAU*t/.70 + 2.4)*pulso(t, .15, .3, 3.5, 3.7) + .3*pulso(t, 4.6, 4.8, 5.3, 5.5)), 'sopla': 1.2*bu, 'ore': ((34*o + 4*math.sin(a), 10*o), (34*o2 + 4*math.sin(a + 1), 10*o2)), 'cola': .25*pulso(t, 1.55, 1.7, 2.2, 2.4), 'menea': .35 + .9*pulso(t, 1.55, 1.7, 2.3, 2.5),
                '+aire': 1.1*math.sin(r), '+cad': (.020*math.sin(a), -.004 + .006*math.sin(r), 0), '+cadg': (0, 0, 1.8*math.sin(a)), '+pec': (-1.6*math.sin(r) + 2*bu, 0, -1.4*math.sin(a)), '+cab': (1.8*math.sin(r - .5) + 7*bu, -11*pulso(t, 1.25, 1.65, 2.05, 2.3) + 12*pulso(t, 2.25, 2.6, 3.0, 3.3), 1.2*math.sin(a)), 'mD': [(1.0, lado('D', .520 + .006*math.sin(a), .610 + .004*math.sin(r), .090 + .010*math.sin(a - .4)))],
                'bo': (.008*math.sin(r + 1), 34*pulso(t, .8, 1.0, 1.9, 2.1) - 40*pulso(t, 2.7, 2.9, 3.9, 4.1), 0, 0), 'bocab': (-10*pulso(t, 2.8, 3.0, 3.8, 4.0), 0, 10*pulso(t, 4.4, 4.5, 5.2, 5.4)), 'boD': (20 + 90*pulso(t, 2.85, 3.0, 3.7, 3.9), 60*pulso(t, 2.85, 3.0, 3.7, 3.9)), 'boI': (20 + 6*math.sin(r), 0), 'bofel': pulso(t, 4.4, 4.45, 5.2, 5.25), 'boore': .4*math.sin(a)}
    return dict(K=[(0, dict(c='normal'))], extra=ex, vive=0, pest=(.7, 2.18, 3.08, 4.9))

@clip('Guardia_loop', 1.5)
def _(M):
    def ex(t, q): a = TAU*t/.75; b = TAU*t/1.5; dy = .010*math.cos(a); return {'+cad': (.012*math.sin(b), -.010 + dy, 0), '+tw': 2.0*math.sin(b), '+aire': .9*math.sin(a), '+cab': (1.4*math.sin(a), 0, 0), '+pec': (1.2*math.sin(a), 0, 0), 'mira': (4*math.sin(b), 0), 'escudo': [(1.0, esc(-.345 + .006*math.sin(b), .672 + .7*dy, .600 + .008*math.sin(a), -3 + .8*math.sin(a), -14, 2))], 'menea': .5, 'bo': (.006*math.cos(a), 5*math.sin(b), 0, 0), 'boD': (100, 60 + 6*math.sin(a)), 'boI': (100, 60 - 6*math.sin(a)), 'sopla': .25 + .25*math.sin(a)}
    return dict(K=[(0, dict(c='concentra'))], extra=ex, vive=0)

def _paso(t, T, f, L_, h, x, yaw, st=.6, tal=26):
    """Un pie que apoya, empuja con la punta y vuela hacia adelante. L_ negativo = camina hacia atrás."""
    u = (t/T + f) % 1.0
    if u < st: v = u/st; return pie(x, L_*(.5 - v), yaw, -10*max(0, 1 - v/.16) + tal*max(0, (v - .62)/.38)**1.4, 0)
    v = (u - st)/(1 - st); return pie(x, -L_*.5 + L_*(v*v*(3 - 2*v)), yaw, tal*(1 - v)**1.3*1.1 - 10*max(0, (v - .7)/.3), h*math.sin(math.pi*v)**.8)
def _marcha(T, L_, h, st, x=.195, yaw=8, tal=26, bob=.018, incl=4, tws=8, bra=.10, alto=.03):
    """Paso pesado: el lomo se ladea con cada pisada, la mano libre bracea y Bolita va rebotando arriba."""
    def ex(t, q):
        a = TAU*t/T; u = abs(math.sin(a + .4)); br = math.sin(a - .2)
        return {'pD': [(1.0, _paso(t, T, 0, L_, h, x, yaw, st, tal))], 'pI': [(1.0, _paso(t, T, .5, L_, h, -x, -yaw, st, tal))], '+tw': -tws*math.cos(a - .25), '+cad': (.026*math.sin(a + .3), -bob*math.cos(2*a + .5), 0), '+cadg': (incl, 0, 4.2*math.sin(a + .3)), '+pec': (0, 0, -3.4*math.sin(a + .3)), '+cab': (2.2*math.cos(2*a), 0, 1.2*math.sin(a)), 'mD': [(1.0, lado('D', .520, .620 + .5*abs(br)*bra, .09 - bra*1.3*br))], 'escudo': [(1.0, esc(-.660, .640 + alto + .010*math.cos(2*a), .300 + .02*math.sin(a), -2, -22, 1.5*math.sin(a)))], 'bo': (.022*u, 6*math.sin(a), 0, 5*math.sin(a)), 'menea': 1.0, '+aire': .7*math.sin(a)}
    return ex
@clip('Caminar_loop', 1.04, base=DESC)
def _(M): f = _marcha(1.04, .34, .070, .62); return dict(K=[(0, dict(c='serio', cad=(0, -.030, 0)))], extra=lambda t, q: dict(f(t, q), boD=(30 + 14*math.sin(TAU*t/1.04), 0), boI=(30 - 14*math.sin(TAU*t/1.04), 0), sopla=.6*pulso(t, .50, .56, .66, .80)), vive=0)
@clip('Correr_loop', .60, base=DESC)
def _(M): f = _marcha(.60, .50, .13, .44, tal=44, bob=.030, incl=17, tws=12, bra=.17, alto=.10); return dict(K=[(0, dict(c='alerta', cad=(0, -.055, 0), pec=(8, 0, 0), cab=(10, 0, 0), ore=((40, 0), (40, 0)), viento=1.0))], extra=lambda t, q: dict(f(t, q), raiz=(0, .028*max(0, math.cos(2*TAU*t/.60 + 2.6)), 0), cola=.7, boD=(150 + 10*math.sin(TAU*t/.30), 0), boI=(70, 40), bofel=1, sopla=.5 + .5*math.sin(TAU*t/.30)), vive=0)
@clip('Retirada_loop', .92)
def _(M):
    f = _marcha(.92, -.28, .055, .60, x=.215, yaw=14, tal=12, bob=.014, incl=2, tws=3)
    def ex(t, q): o = f(t, q); [o.pop(k) for k in ('mD', 'escudo')]; a = TAU*t/.92; return dict(o, escudo=[(1.0, esc(.02 + .010*math.sin(a), .800 + .008*math.cos(2*a), .790, -4, 0, 1.2*math.sin(a)))], mira=(9*math.sin(a), 0), boD=(25, 95), boI=(20, 0), bocab=(0, 14*math.sin(a), 0))
    return dict(K=[(0, dict(c='alerta', cad=(0, -.075, -.03), cadg=(3, 0, 0), tw=26, mD=A_DOS))], extra=ex, vive=0)

# ============================================================================== personalidad
@clip('Te_vio', 3.4, (.50, 1.72, 2.20), base=DESC)
def _(M):
    a, v, c_ = M; saca = lambda l: ld(l, mano((.445, 1.655, .330), 'Cabeza', (-.3, .75, .5), (-.8, -.3, -.2), 'agarra', codo=(1, .1, .2))); EN = lambda l: lugar('Mano' + l, (0, -.010, .010), (0, 0, 0))
    K = une_k([(0, dict(c='aburrido', boca=0)), (.12, dict(boca=6)), (.26, dict(boca=0)), (.38, dict(boca=6, cab=(4, -14, 0)))], [(a, dict(c='sorpresa', cab=(-10, 0, 0), raiz=(0, .035, 0), boca=9), 'r', .10), (a + .13, dict(raiz=(0, 0, 0)), 'a', .1), (a + .32, dict(boca=0, c='alerta', cab=(4, 0, 0)))],
              [(.98, dict(escudo=PLANTADO, mI=lado('I')), 's', .24), (1.30, dict(mD=saca('D'), mI=saca('I'), cab=(20, 0, 0), pec=(5, 0, 0), c='concentra'), 's', .30), (1.44, dict(cab=(12, 0, 0)), 'd', .1), (1.31, dict(fundaD=CINTO['D'], fundaI=CINTO['I']), 's', .02)],
              [(1.72 - .06, dict(mD=mano((.36, .70, .24), 'raiz', (-.2, -1, .2), (-1, 0, 0), 'agarra'), mI=mano((-.36, .70, .24), 'raiz', (.2, -1, .2), (1, 0, 0), 'agarra')), 's', .26)],
              [(v + .14, dict(visor=1), 'a', .10), (v + .12, dict(cab=(22, 0, 0)), 'a', .10), (v + .30, dict(cab=(4, 0, 0))), (v + .20, dict(faro=1), 'p', .01), (v + .18, dict(cola=1)), (c_ + .02, dict(mI=MLADO), 's', .2), (c_ + .34, dict(bis(0, 0), **GDIA, c='enojo'), 's', .30)], vapor_(c_ + .5),
              [(.30, dict(bocab=(0, 0, 8), bofel=1)), (a + .02, dict(bo=(.05, 0, 0, 0), bofel=0, boore=1, boD=(150, 0), boI=(150, 0)), 'd', .08), (a + .3, dict(bo=(0, 0, 0, 0)))], MANDA(v + .3), [(3.1, dict(boD=(25, 95)))])
    K = [k for k in K if not ('fundaD' in k[1] and k[0] > 1.0)] + [(1.32, dict(fundaD=EN('D'), fundaI=EN('I')), 'p', .01), (1.74, dict(fundaD=CINTO['D'], fundaI=CINTO['I']), 's', .10)]
    return dict(K=sorted(K, key=lambda q: q[0]), fx=lambda t, C: une(palabra_('FxAlerta', t, a, (.10, 1.95, .10), 1.3, .6), palabra_('FxClac', t, v + .14, (.45, 1.60, .50), 1.0, .4)))

@clip('Saludo', 3.2, (.40, .72), base=DESC)
def _(M):
    a, b = M
    K = une_k([(0, dict(c='serio')), (a - .12, dict(escudo=esc(-.660, .760, .300, -2, -22, 0), pD=pie(.205, .015, 14, arco=0)), 's', .22), (a, dict(escudo=esc(-.640, .628, .290, 0, -18, 0), pD=pie(.115, 0, 12, arco=.09), pI=pie(-.115, 0, -12), cad=(0, 0, 0), pec=(-7, 0, 0)), 'a', .12), (b, dict(mD=venia(), cab=(-5, 0, 0), c='orgullo'), 'r', .22), (1.75, dict(mD=venia())), (2.0, dict(mD=lado('D'), pec=(3, 0, 0)), 's', .22), (2.15, dict(c='tierno', comis=(.8, .8), cab=(0, 0, 8)))],
              [(2.36, dict(mD=ld('D', mano((.500, 1.180, .220), 'raiz', (.1, 1, .1), (0, 0, 1), 'abierta', codo=(.9, -.8, -.1)))), 's', .22), *[(2.46 + .13*i, dict(mD=ld('D', mano((.500 + .035*(-1)**i, 1.185, .220), 'raiz', (.1 + .22*(-1)**i, 1, .1), (0, 0, 1), 'abierta', codo=(.9, -.8, -.1))))) for i in range(4)], (3.14, dict({k: DESC[k] for k in ('mD', 'pD', 'pI', 'cad', 'cab')}, c='normal', comis=(0, 0)), 's', .24)],
              [(b + .06, dict(boD=BO['casco'], bocab=(-6, 0, 0)), 'r', .14), (1.8, dict(boD=BO['casco'])), (2.0, dict(boD=(150, 0), bofel=1)), *[(2.2 + .13*i, dict(boD=(150 - 40*(i % 2), 0))) for i in range(6)], (3.12, dict(boD=(20, 0), bofel=0, bocab=(0, 0, 0)))])
    return dict(K=K, fx=lambda t, C: une(onda(0, t, a, -.55, .25, .8), golpe(1, t, b + .02, (.36, 1.42, .42), .5)))

@clip('Golpe', .70)
def _(M): return dict(K=[(0, dict(c='serio')), (.06, dict(c='dolor', cab=(-14, 14, 0), pec=(-3, 0, 0), raiz=(0, 0, -.035), tw=30, ore=((44, 0), (44, 0)), bo=(.05, 0, 0, 0), boD=(140, 0), boI=(140, 0), boore=-1), 'd', .05), (.26, dict(c='enojo', bo=(0, 0, 0, 0))), (.30, dict(sopla=1.2)), (.64, dict(c='serio', cab=(2, -4, 0), pec=(5, 0, 0), raiz=(0, 0, 0), tw=40, ore=((0, 0), (0, 0)), boD=(0, 0), boI=(0, 0), boore=0, sopla=0), 's', .34)], fx=lambda t, C: golpe(0, t, .03, (.06, 1.22, .74), 1.0))
@clip('Bloqueo', 1.1, (.20,))
def _(M):
    b = M[0]
    return dict(K=une_k([(0, dict(c='concentra')), (.16, dict(escudo=FRENTE, tw=30, mD=A_DOS, cad=(0, -.13, -.03), cadg=(8, 0, 0), pec=(9, 0, 0), cab=(12, 0, 0), c='esfuerzo'), 'd', .14), (b + .05, dict(raiz=(0, 0, -.045), escudo=esc(.02, .800, .745, -2, 0, 0)), 'd', .06), (.55, dict(c='enojo', escudo=FRENTE, raiz=(0, 0, 0))), (1.04, dict({k: L.GUARDIA[k] for k in ('cad', 'cadg', 'pec', 'tw', 'cab', 'escudo', 'mD')}, c='serio'), 's', .30)], [(.14, dict(bo=(-.12, 0, 0, 0), boore=-1), 'd', .1), (.6, dict(bo=(0, 0, 0, 0), boore=0))]), fx=lambda t, C: une(golpe(0, t, b, (.02, .95, .96), 1.0), palabra_('FxTonk', t, b + .01, (.15, 1.75, .90), .85, .45)))

@clip('Golpe_fuerte', 3.0, (.05, .62))
def _(M):
    h, s0 = M; ATR = lambda l: ld(l, mano((.430, .640, -.200), 'raiz', (.3, -.5, -1), (0, -1, 0), 'plana', codo=(1, 0, -.5)))
    K = une_k([(0, dict(c='serio')), (h + .03, dict(c='dolor', cab=(-28, 14, 0), pec=(-14, 0, 0), cin=(-6, 0, 0), boca=18, ore=((50, 0), (50, 0))), 'd', .06), (.26, dict(raiz=(0, .02, -.20), cadg=(-10, 0, 0), pD=pie(.24, -.30, 30, arco=.06), mD=mano((.60, 1.06, .22), 'raiz', (.6, .6, .5), (0, 0, 1), 'abierta')), 's', .20), (.44, dict(pI=pie(-.24, -.12, -20, -20, arco=.05)), 's', .18), (s0, dict(raiz=(0, -.455, -.42), cadg=(-12, 0, 0), pec=(4, 0, 0), cin=(0, 0, 0), pD=pie(.29, -.02, 28, -34), pI=pie(-.29, .02, -28, -34), mD=ATR('D'), escudo=piso_(-.76, -.30, y=.618, g=(-14, -40, 6)), mI=ATR('I'), boca=6, c='equis', cab=(8, 0, 0)), 'a', .24), (s0 + .10, dict(raiz=(0, -.395, -.43)), 'd', .09), (s0 + .21, dict(raiz=(0, -.455, -.43)), 'a', .1)],
              [(s0 + .34, dict(c='mareo', boca=0, cab=(8, 0, 12))), (1.28, dict(cab=(8, 0, -12))), (1.56, dict(cab=(4, 0, 10), c='enojo'), 's', .2), (1.70, dict(cab=(4, 0, -10))), (1.84, dict(cab=(0, 0, 0)))], vapor_(1.86), [(2.14, dict(raiz=(0, -.22, -.30), cadg=(26, 0, 0), pec=(12, 0, 0), pD=pie(.24, -.36, 30), pI=pie(-.24, -.14, -6), mD=mano((.44, .42, .30), 'raiz', (.1, -1, .3), (-1, 0, 0), 'puno'), c='esfuerzo'), 's', .26), (2.50, dict(bis(0, -.20), **GDIA, c='enojo'), 's', .34), (2.95, dict(bis(0, 0), c='serio', ore=((0, 0), (0, 0))), 's', .36)],
              [(h + .05, dict(boore=-1, boD=(150, 0), boI=(150, 0))), (s0, dict(bo=(0, 0, 0, 0))), (s0 + .22, dict(bo=(.34, 160, 0, 0)), 'd', .20), (s0 + .46, dict(bo=(-.02, 360, 0, 0)), 'a', .24), (s0 + .47, dict(bo=(-.02, 0, 0, 0)), 'p', .01), (s0 + .6, dict(bo=(0, 0, 0, 0), bocab=(0, 0, 20))), (1.9, dict(bocab=(0, 0, 0), boore=0, boD=(25, 95), boI=(20, 0))), (2.9, dict(boD=(0, 0), boI=(0, 0)))])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (.04, 1.20, .74), 1.6), onda(0, t, s0, 0, -.45, 1.2), palabra_('FxBum', t, s0 + .01, (.55, 1.15, -.2), .7, .5), aturdido(t, s0 + .3, 1.60, 'Cabeza', (0, 1.72, .30), .26)))

@clip('Aturdido_loop', 2.0, base=PARADO)
def _(M):
    def ex(t, q): a = TAU*t/2.0; return {'+cadg': (6*math.sin(a), 0, 6*math.cos(a)), '+pec': (4*math.sin(a + .6), 0, 4*math.cos(a + .6)), '+cab': (9*math.sin(a + 1.2), 0, 12*math.cos(a + 1.2)), '+cad': (.036*math.cos(a), 0, .024*math.sin(a)), 'bo': (-.02, 20*math.sin(a), 0, 16*math.cos(a)), 'bocab': (0, 0, 26*math.sin(a)), 'mD': [(1.0, lado('D', .56, .64 + .03*math.sin(a), .14 + .07*math.sin(a), 'floja'))], 'mI': [(1.0, lado('I', .56, .64 + .03*math.cos(a), .14 + .07*math.cos(a), 'floja'))], 'menea': 1.2}
    def gira(t, C):
        o = {}
        for i in range(5): a = TAU*(t/2.0 + i/5); o[f'FxGiro{i}'] = dict(p=V(math.sin(a)*.27, 1.74 + .024*math.sin(TAU*t/1.0 + i*2), .28 + math.cos(a)*.27), en='Cabeza', gira=False, g=(0, 0, t*180 + 40*i), s=1.3)
        return o
    return dict(K=[(0, dict(c='mareo', cad=(0, -.07, 0), cadg=(8, 0, 0), boca=12, lengua=1, ore=((30, 24), (30, 24)), pD=pie(.25, .06, 18), pI=pie(-.25, -.04, -18), visor=.35, faro=-1))], extra=ex, fx=gira, vive=0)

@clip('Teje', 7.4, (1.30, 3.00, 4.35), base=PARADO)
def _(M):
    a, b, m_ = M; BA = dict(SENTADO, pec=(13, 0, 0), ovilloa=piso_(.62, .46, y=.085, s=1.15), cab=(15, -6, 0))
    ac = lambda t: pulso(t, .15, .35, 3.75, 3.95); F = lambda t: TAU*t/.46
    def pal(l, t):
        g = 1 if l == 'D' else -1; f = F(t) + (0 if g > 0 else math.pi); k = ac(t); return lugar('raiz', (g*(.115 + .012*math.sin(f)*k), .835 + .022*math.cos(f)*k, 0.505 + .010*math.sin(f)*k), (12 + 9*math.sin(f)*k, 0, g*(56 + 9*math.cos(f)*k)))
    def man(l, t):
        g = 1 if l == 'D' else -1; f = F(t) + (0 if g > 0 else math.pi); k = ac(t); return mano((g*(.170 + .012*math.sin(f)*k), .797 + .022*math.cos(f)*k, 0.490 + .010*math.sin(f)*k), 'raiz', (-g*.75, .35, .55), (-g*.4, -.2, -.85), 'pinza', codo=(g*.6, -1, -.2))
    def ex(t, q):
        o = {}
        if t < m_ - .30:
            for l, n in (('D', 'pal0'), ('I', 'pal1')): o[n] = [(1.0, pal(l, t))]; o['m' + l] = [(1.0, man(l, t))]
            j = 0 if t < a else (1 if t < b else 2); T_ = lugar('raiz', (0, .860, .520), (4 + 3*math.sin(F(t))*ac(t), 0, 2*math.sin(F(t))*ac(t))); o[f'tej{j}'] = [(1.0, T_)]
        o['+cab'] = (0, 3*math.sin(F(t)/2)*ac(t), 0); return o
    AL = lambda l: ld(l, mano((.190, 1.130, .480), 'raiz', (-.3, .8, .4), (-.6, -.3, -.6), 'pinza', codo=(1, -.5, -.2)))
    K = une_k([(0, dict(BA, c='concentra', lengua=0, comis=(.3, 0))), (.5, dict(lengua=1, boca=5)), (1.9, dict(c='esfuerzo')), (2.4, dict(c='concentra'))], [(a - .02, dict(bocab=(30, -30, 0))), (3.4, dict(c='astuto', comis=(.7, .7), lengua=0, boca=0))],
              [(m_ - .30, dict(mD=man('D', m_), mI=man('I', m_), tej2=lugar('raiz', (0, .860, .520), (4, 0, 0)))), (m_ - .29, dict(pal0=NADA, pal1=NADA, tej0=NADA, tej1=NADA), 'p', .01), (m_ + .06, dict(mD=AL('D'), mI=AL('I'), tej2=lugar('raiz', (0, 1.170, .500), (0, 0, 0), 1.25), cab=(6, 0, 0), pec=(4, 0, 0), c='ilusion', comis=(1, 1)), 'r', .34)],
              [(5.05, dict(mira=(0, 10), cab=(-6, 0, 10))), (5.35, dict(tej2=lugar('raiz', (.18, 1.150, .500), (0, -26, 0), 1.25), mD=ld('D', mano((.360, 1.110, .390), 'raiz', (-.3, .8, .4), (-.6, -.3, -.6), 'pinza', codo=(1, -.5, -.2))), mI=mano((-.010, 1.090, .500), 'raiz', (.4, .8, .3), (.6, -.3, -.6), 'pinza', codo=(-1, -.6, -.2)), cab=(4, -14, -8), c='tierno', mira=(-6, 0)), 's', .34), (6.1, dict(c='feliz')), (6.4, dict(cab=(4, -14, 6))), (6.8, dict(cab=(4, -14, -8))), (7.2, dict(cab=(4, -14, 4)))],
              [(0, dict(bocab=(24, 0, 0))), (2.0, dict(bocab=(24, 30, 0))), (2.9, dict(bocab=(24, -10, 0))), (m_ + .1, dict(bocab=(0, 0, 0), boore=1, bofel=1, boD=(20, 95), boI=(20, 95)), 'r', .16)], *[[(m_ + .30 + .16*i, dict(boD=(20 - 30*(i % 2), 95), boI=(20 - 30*(i % 2), 95)))] for i in range(14)])
    return dict(K=K, extra=ex, fx=lambda t, C: une(corazones_(t, m_ + .5, (.10, 1.72, .30), 1.5), *[golpe(i, t, q, (0, .80, .55), .45) for i, q in enumerate((a, b))], notas(t, .4, 3.8, (.34, 1.35, .40))), pest=(.9, 2.2, 3.55, 5.3))

@clip('Bufanda_para_Bolita', 7.0, (1.42, 3.05, 4.70), base=PARADO)
def _(M):
    a, b, c_ = M; EN = lambda y=0, **k: lugar('raiz', (.215, .905 + y, .520), (0, 16, 0), **k); PAL = lambda y=0: ld('D', mano((.215, .885 + y, .515), 'raiz', (.25, .1, 1), (0, 1, 0), 'plana', codo=(1, -.7, -.1))); CU = lugar('Bolita', (0, .172, .012), (0, 0, 0), 1.10)
    be = lambda p, **k: lugar('ManoI', p, (0, 0, 0), **k); tr = lambda x, y, z: mano((x, y, z), 'raiz', (.5, .2, .8), (.8, -.4, 0), 'pinza', codo=(-1, -.5, -.2)); NA = lugar('Cabeza', (.205, .930, .640), (0, 62, 14), 1.0, arco=.05)
    K = une_k([(0, dict(c='tierno', comis=(.5, .5), mI=ld('I', mano((.120, .640, -.300), 'Cadera', (-.9, -.2, 0), (0, 0, -1), 'pinza', codo=(1, 0, -.6))), bufb=be((0, -.03, .03)))), (.55, dict(mira=(0, 16), cab=(-8, 0, -10))), (.95, dict(mD=PAL(.03), cab=(8, -8, 0), mira=(-6, -4), c='ilusion'), 's', .36)],
              [(1.02, dict(bolita=PUESTO)), (a, dict(bolita=dict(EN(), arco=.42)), 'l', .40), (a + .05, dict(mD=PAL(-.035), bolita=EN(-.035)), 'd', .05), (a + .22, dict(mD=PAL(), bolita=EN()), 's', .16), (1.03, dict(tapa=1)), (a + .1, dict(comis=(.9, .9)))],
              [(2.10, dict(mI=tr(-.080, .960, .560), c='astuto', cab=(10, -10, 0)), 's', .42), (2.45, dict(mI=tr(-.080, .960, .560))), (b - .28, dict(mI=tr(.090, 1.170, .600)), 's', .26), (b, dict(mI=tr(.135, 1.080, .590)), 's', .22), (b - .02, dict(bufb=be((0, -.03, .03)))), (b + .01, dict(bufb=CU), 's', .04), (b + .34, dict(mI=tr(.040, 1.040, .580)), 's', .22), (b + .5, dict(mI=tr(.125, 1.070, .590)), 's', .14), (b + .64, dict(mI=tr(.040, 1.040, .580)), 's', .14), (b + .9, dict(mI=lado('I', .47, .74, .16), c='ilusion', cab=(8, -10, -10)), 's', .3)],
              [(c_, dict(bolita=NA, mD=ld('D', mano((.225, .905, .560), 'raiz', (.25, .1, 1), (0, 1, 0), 'plana', codo=(1, -.7, -.1))), c='sorpresa', cab=(4, 0, 0), mira=(5, -14)), 's', .26), (c_ + .45, dict(c='sereno', comis=(1, 1), cab=(4, 0, -10), mira=(0, 0)), 's', .3), *[(5.45 + .3*i, dict(cab=(4, 0, -10 + 7*(i % 2)))) for i in range(6)]],
              [(.3, dict(bocab=(10, -30, 0))), (.9, dict(bocab=(20, 0, 0))), (a, dict(boD=(150, 0), boI=(150, 0))), (a + .2, dict(boD=(20, 0), boI=(20, 0))), (2.1, dict(bocab=(-14, -20, 0), boore=1)), (b + .1, dict(bocab=(16, 0, 0), bofel=0)), (b + .5, dict(bofel=1, boD=(20, 95), boI=(20, 95), bocab=(0, 0, 0)), 's', .2), *[(b + .7 + .14*i, dict(boD=(20 - 34*(i % 2), 95), boI=(20 - 34*(i % 2), 95))) for i in range(6)], (c_, dict(boD=(20, 20), boI=(80, 0), bocab=(-4, 0, 14)), 's', .2)])
    return dict(K=K, fx=lambda t, C: une(corazones_(t, c_ + .2, (.15, 1.62, .45), 1.8, 4, .25), rubor(t, c_ + .1, 6.9), golpe(0, t, b + .02, (.21, 1.12, .62), .5)), pest=(1.8, 3.9))

@clip('Se_esconde', 6.4, (.62, 3.10), base=PARADO)
def _(M):
    a, p = M; AG = dict(raiz=(0, -.235, 0), cad=(0, 0, 0), cadg=(20, 0, 0), pec=(16, 0, 0), pD=pie(.265, .10, 30), pI=pie(-.265, .10, -30)); MA = piso_(.04, .74, s=1.45)
    ay = lambda l: ld(l, mano((.120, 1.265, .575), 'Cabeza', (-.55, .82, -.1), (0, 0, -1), 'plana', codo=(1, -.6, .2)))
    K = une_k([(0, dict(c='susto', mata=MA, cab=(0, 20, 0))), (.22, dict(cab=(0, -20, 0), mira=(-14, 0)), 's', .16), (a, dict(AG, mD=ay('D'), mI=ay('I'), cab=(22, 0, 0), c='miedo', mira=(0, 0), cola=-1), 's', .30), (a + .08, dict(raiz=(0, -.270, 0)), 'd', .08), (a + .24, dict(raiz=(0, -.235, 0))), (a + .1, dict(mata=dict(MA, s=1.52)), 'd', .08), (a + .3, dict(mata=MA))],
              *[[(1.3 + .13*i, dict(raiz=(.010*(-1)**i, -.235, 0)))] for i in range(9)], [(p, dict(mD=ld('D', mano((.235, 1.090, .560), 'Cabeza', (-.55, .82, -.1), (0, 0, -1), 'plana', codo=(1, -.6, .2))), c='alerta', cab=(18, 0, 6)), 's', .24), (p + .4, dict(mira=(18, 0))), (p + .85, dict(mira=(-18, 0))), (p + 1.3, dict(mira=(0, 6), c='astuto', comis=(.7, .7))), (p + 1.75, dict(mD=ay('D'), cab=(24, 0, 0), comis=(1, 1)), 's', .2)],
              [(p + 2.2, dict(cola=.6, menea=1.6)), (6.3, dict(cola=.6))],
              [(a, dict(bocab=(0, 0, 0))), (1.5, dict(bocab=(16, 20, 0))), (2.1, dict(bocab=(0, 40, 0), boD=(80, 40), boI=(80, 40)), 's', .2), (2.7, dict(boD=(20, 0), boI=(20, 0), bocab=(10, 0, 0))), (4.9, dict(boD=(132, 70), bocab=(26, 0, 10)), 's', .24), (6.3, dict(boD=(132, 70), bocab=(26, 0, -10)))])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxEpa', t, 2.0, (.10, 1.85, .10), 1.2, .9), hojas(t, a, (.04, .45, .74), (0, 6)), sudor(t, 1.2, 2.9)), pest=(2.2, 3.7))

@clip('Casi_la_pisa', 6.8, (.80, 2.45, 4.30), base=PARADO)
def _(M):
    a, b, c_ = M; FL = piso_(.250, .40, s=1.35); BR = lambda l, k: ld(l, mano((.700, 1.080 + .07*k, .06), 'raiz', (1, .35 + .3*k, .1), (0, -1, .2), 'abierta', codo=(.7, -.5, -.6)))
    ALTO = lambda k=0: pie(.245, .370, 10, -16 + 6*k, .285 + .02*k)
    K = une_k([(0, dict(c='serio', flor=FL, raiz=(0, 0, -.30), pD=pie(.205, -.45, 12), pI=pie(-.205, -.14, -12), mira=(0, 10))), (.30, dict(raiz=(-.04, 0, -.14), cadg=(3, 0, -4)), 's', .3), (.32, dict(pD=pie(.21, -.20, 10, 24, .10)), 'a', .22), (a - .06, dict(pD=ALTO(), raiz=(-.10, 0, -.06), cadg=(0, 0, -7)), 's', .30)],
              [(a, dict(c='sorpresa', mira=(-2, -20), cab=(16, -8, 0), boca=12), 'r', .10), (a + .10, dict(mD=BR('D', 1), mI=BR('I', 0), pec=(-6, 0, 0)), 's', .16), *[(a + .28 + .17*i, dict(cadg=(3*(-1)**i, 0, -7 + 7*(-1)**i), mD=BR('D', (i + 1) % 2), mI=BR('I', i % 2), pD=ALTO((-1)**i), pec=(-3 + 4*(-1)**i, 0, 0))) for i in range(7)], (a + .3, dict(c='susto')), (1.9, dict(c='esfuerzo', boca=6))],
              [(b - .26, dict(pD=pie(.34, .02, 14, 0, .22)), 's', .24), (b, dict(pD=pie(.360, -.10, 24), raiz=(0, 0, -.10), cadg=(4, 0, 0), pec=(3, 0, 0), mD=lado('D'), mI=lado('I'), boca=0, cab=(18, -6, 0)), 's', .22), (b + .12, dict(c='sereno', sopla=1.2)), (b + .5, dict(sopla=0, c='tierno', comis=(.7, .7)))],
              [(3.45, dict(raiz=(-.05, -.250, -.12), cadg=(24, 0, 0), pec=(16, 0, 0), cab=(26, 10, 0), pI=pie(-.24, .10, -10), mD=mano((.330, .560, .500), 'raiz', (-.2, -.8, .5), (-1, 0, 0), 'pinza', codo=(1, 0, -.3)), mI=mano((-.200, .540, .400), 'raiz', (.2, -1, .1), (0, 0, -1), 'plana')), 's', .44), (3.46, dict(bufb=lugar('ManoD', (0, -.035, .02), (0, 0, 0))), 'p', .01), (c_ - .30, dict(mD=mano((.250, .600, .520), 'raiz', (-.2, -.8, .5), (-1, 0, 0), 'pinza', codo=(1, 0, -.3)))), (c_, dict(bufb=piso_(.250, .40, 60, y=.050, s=.82), mD=mano((.330, .580, .480), 'raiz', (-.2, -.8, .5), (-1, 0, 0), 'pinza', codo=(1, 0, -.3))), 's', .26), (c_ + .3, dict(c='feliz', comis=(1, 1)))],
              [(c_ + .55, dict(raiz=(-.05, -.250, -.18), cadg=(12, 0, 0), pec=(10, 0, 0), mD=mano((.36, .62, .20), 'raiz', (-.1, -1, .3), (-1, 0, 0), 'plana', codo=(1, 0, -.4))), 's', .34), (c_ + .6, dict(cab=(20, 14, 10)), 's', .2), (c_ + 1.0, dict(cab=(20, 14, -4))), (c_ + 1.4, dict(cab=(20, 14, 10))), (c_ + 2.2, dict(cab=(20, 14, 0))), (c_ + .1, dict(cola=.5, menea=1.6))], huele(5.3, 5.8),
              [(a, dict(boD=(150, 0), boI=(150, 0), boore=1, bo=(.05, 0, 0, 0)), 'd', .1), *[(a + .3 + .17*i, dict(bo=(.02, 0, 0, 14*(-1)**i))) for i in range(7)], (b, dict(bo=(0, 0, 0, 0), boD=(0, 0), boI=(0, 0), boore=0)), (3.6, dict(bocab=(24, 0, 0))), (c_ + .4, dict(bofel=1, boD=(20, 95), boI=(20, 95)))])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, a, (.10, 1.95, .10), 1.3, .6), sudor(t, 1.1, 2.6), corazones_(t, c_ + .35, (.250, .34, .44), 1.5, 4, .16)), pest=(b + .7, 5.0))

@clip('Duerme_loop', 5.0, base=PARADO)
def _(M):
    AB = lambda l, k=0: ld(l, mano((.150, .700 + .014*k, .370), 'raiz', (-.85, .1, .25), (-.1, -.1, -1), 'suave', codo=(1, -.6, -.1)))
    def ex(t, q): a = TAU*t/5.0; r = math.sin(a); return {'+aire': 1.8*r, '+pec': (-2.8*r, 0, 0), '+cab': (3.4*math.sin(a - .4), 0, 0), 'cach': (.90 + .16*max(0, -math.cos(a)),)*2, 'boca': 3 + 6*max(0, r), 'sopla': .9*max(0, -math.cos(a)), 'mD': [(1.0, AB('D', r))], 'mI': [(1.0, AB('I', r))], 'ore': ((38 + 26*pulso(t, 1.2, 1.26, 1.32, 1.4) + 26*pulso(t, 1.5, 1.56, 1.62, 1.7), 0), (38, 0)), 'menea': .2 + 1.1*pulso(t, 2.9, 3.0, 3.5, 3.7), 'bolaf': [(1.0, lugar('Cabeza', (.01, 1.590 + .004*r, .255), (10, 20, 4*r), 1 + .03*r))]}
    return dict(K=[(0, dict(SENTADO, c='sereno', comis=(.6, .6), cab=(24, 0, 12), pec=(15, 0, 0), bolita=NADA, tapa=.0, faro=-1, lengua=.3, escudo=piso_(-.92, .30, y=.618, g=(-10, -4, 0)), ovilloa=piso_(.62, .46, y=.085, s=1.15)))], extra=ex, fx=lambda t, C: zetas(t, 5.0, (.30, 1.62, .30)), vive=0)

@clip('Espejo', 7.0, (1.20, 2.50, 4.60), base=PARADO)
def _(M):
    a, b, c_ = M; ES = piso_(-.10, 1.18, y=.622, g=(-7, 176, 0)); FLEX = lambda l, y=1.250, x=.640: ld(l, mano((x, y, .120), 'raiz', (-.5, .75, .1), (-1, 0, -.2), 'puno', codo=(1, -.15, -.1))); BAJO = lambda l: ld(l, mano((.330, .640, .330), 'raiz', (-.9, -.2, .3), (-.2, .2, -1), 'puno', codo=(1, .15, -.1))); D0 = dict(escudo=ES, raiz=(0, 0, -.10), pD=pie(.215, -.09, 16), pI=pie(-.215, -.09, -16))
    K = une_k([(0, dict(D0, c='normal', mira=(0, -4))), (.45, dict(cab=(4, 0, 12), mira=(0, -4), c='astuto')), (.85, dict(cab=(4, 0, -10)))], [(a, dict(mD=FLEX('D'), mI=FLEX('I'), pec=(-7, 0, 0), cab=(-4, 0, 0), cad=(0, .008, 0), c='furia', llama=0, boca=14, comis=(0, 0)), 'r', .30), (a + .4, dict(boca=0, c='enojo')), (a + .55, dict(mD=FLEX('D', 1.29, .610), mI=FLEX('I', 1.29, .610)), 'd', .1), (a + .75, dict(mD=FLEX('D'), mI=FLEX('I')))],
              [(b - .3, dict(cad=(0, -.03, 0))), (b, dict(mD=BAJO('D'), mI=BAJO('I'), cadg=(14, 0, 0), pec=(16, 0, 0), cab=(6, 0, 0), cad=(0, -.10, 0), c='furia', llama=0, boca=22), 'r', .28), (b + .5, dict(boca=0, c='enojo'))], vapor_(b + .55), [(b + .9, dict(tw=-34, cab=(2, 16, 0), mD=FLEX('D'), mI=mano((-.300, .720, .300), 'raiz', (.9, .1, .3), (.2, .2, -1), 'puno'), cadg=(2, 0, 0), pec=(-2, 0, 0), cad=(0, -.03, 0), c='orgullo', comis=(.6, .2)), 's', .34), (b + 1.3, dict(mira=(14, 6)))],
              [(c_ - .4, dict(tw=0, mD=cintura('D'), mI=cintura('I'), cab=(2, 0, 0), pec=(-4, 0, 0), c='astuto', mira=(0, -4), comis=(.8, .8)), 's', .34), (c_, dict(cab=(-4, 0, 14), c='amor'), 'r', .2), (c_ + .15, dict(boca=8)), (c_ + .32, dict(boca=0)), (c_ + 1.1, dict(c='verguenza', cab=(8, 24, 6), mira=(16, 6), comis=(.5, .5), mD=ld('D', mano((.160, .960, .420), 'raiz', (-.6, .6, .2), (-.2, 0, -1), 'suave', codo=(1, -.5, 0)))), 's', .24), (6.7, dict(cab=(10, 24, 2)))],
              [(a + .12, dict(boD=(95, 100), boI=(95, 100), boore=1), 'r', .2), (a + .7, dict(boD=(95, 125), boI=(95, 125))), (b + .12, dict(boD=(20, 60), boI=(20, 60), bocab=(16, 0, 0)), 'r', .2), (b + 1.0, dict(boD=(95, 110), boI=(20, 40), bocab=(0, -20, 0))), (c_ - .2, dict(boD=(20, 0), boI=(20, 0), bocab=(0, 0, 0))), (c_ + .7, dict(bofel=1, boD=(20, 95), boI=(20, 95))), *[(c_ + .9 + .14*i, dict(boD=(20 - 34*(i % 2), 95), boI=(20 - 34*(i % 2), 95))) for i in range(8)]])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, a, (.0, 1.0, .95), .7), corazones_(t, c_ + .1, (-.02, 1.25, .95), 1.1, 3, .2), rubor(t, c_ + 1.0, 6.9)), pest=(.6, 4.3))

@clip('Revolcon', 6.2, (.85, 1.55, 4.05), base=PARADO)
def _(M):
    a, b, c_ = M; EC_ = dict(cad=(0, 0, 0), cadg=(0, 0, 0), pec=(-6, 0, 0), cin=(0, 0, 0), tw=0, flojo=.6); PA = lambda k, s=1: pata((.24*s, .34 + .05*k, .20 + .06*k), (.35*s, .5, 1), (0, -.6, .9), rod=(.5*s, .2, 1)); BR = lambda l, k=0: ld(l, mano((.560, 1.120 + .05*k, .300 + .05*k), 'raiz', (.3, .3, 1), (-.4, 0, -.6), 'floja', codo=(1, -.2, -.2)))
    BO_ = lambda k=0.0: piso_(.92, .30, 20 + k*0, y=.002 + .05*k)
    K = une_k([(0, dict(c='ilusion', comis=(.6, .6))), (.30, dict(cab=(14, 14, 0), mira=(8, -10)), 's', .2), (0, dict(escudo=piso_(-1.42, -.42, y=.618, g=(-7, 4, 0)))), (.25, dict(bolita=PUESTO)), (.62, dict(bolita=dict(BO_(), arco=.40)), 's', .36), (a - .1, dict(raiz=(-.05, -.24, .05), cadg=(14, 0, -10), pD=pie(.30, .06, 26), pI=pie(-.24, .10, -16), mI=mano((-.52, .52, .24), 'raiz', (-.3, -1, .2), (0, 0, -1), 'plana')), 's', .3), (a - .02, dict(cae=0), 'l')],
              [(a + .16, dict(EC_, raiz=(-.30, -.2, .02), gir=(-30, 0, 78), cae=1, pD=PA(0), pI=PA(.5, -1), mD=BR('D'), mI=BR('I'), c='sereno', cab=(-8, 0, 0)), 'a', .30), (a + .15, dict(cae=1), 'l', .22), (a + .26, dict(bota=.05), 'd', .08), (a + .36, dict(bota=0), 'a', .1), (b, dict(gir=(-84, 0, 14), raiz=(-.10, -.2, .02), cab=(40, 16, 0)), 's', .36), (b + .02, dict(c='feliz', boca=12, comis=(1, 1), lengua=.7))],
              *[[(b + .28 + .26*i, dict(gir=(-84, 0, 14 - 28*((i + 1) % 2)), raiz=(-.10 + .20*((i + 1) % 2), -.2, .02), pD=PA(1 - (i % 2)), pI=PA(i % 2, -1), mD=BR('D', i % 2), mI=BR('I', 1 - (i % 2)), cab=(46, 16, 14*(-1)**i)), 's', .24)] for i in range(8)],
              [(3.72, dict(gir=(-40, 0, 74), cab=(0, 0, 0), raiz=(-.26, -.2, .02), boca=0, lengua=0, c='alerta'), 's', .28), (c_ - .02, dict(cae=1)), (c_ + .16, dict(cae=0, gir=(0, 0, 0), raiz=(.02, -.24, 0), cadg=(24, 0, 0), pec=(14, 0, 0), flojo=0, pD=pie(.26, .02, 20), pI=pie(-.26, .02, -20), mD=mano((.40, .42, .32), 'raiz', (.1, -1, .2), (0, 0, -1), 'plana'), mI=mano((-.40, .42, .32), 'raiz', (-.1, -1, .2), (0, 0, -1), 'plana'), cab=(10, 0, 0)), 's', .34), (c_ + .55, dict(raiz=(0, -.03, 0), cadg=(4, 0, 0), pec=(4, 0, 0), pD=pie(.25, .02, 18), pI=pie(-.25, .02, -18), mD=lado('D', .56, .66), mI=lado('I', .56, .66), c='esfuerzo'), 's', .3)],
              *[[(c_ + .62 + .075*i, dict(cadg=(6, 26*(-1)**i, 0), pec=(6, 20*(-1)**i, 0), cab=(4, -10*(-1)**i, 24*(-1)**i), cach=(1.05 - .2*(i % 2), .85 + .2*(i % 2))), 's', .07)] for i in range(9)], [(c_ + 1.36, dict(cadg=(0, 0, 0), pec=(2, 0, 0), cab=(-4, 0, 8), c='sereno', comis=(.9, .9), cach=(.9, .9), raiz=(0, 0, 0)), 's', .2), (c_ + 1.5, dict(bolita=dict(PUESTO, arco=.45)), 's', .40), (5.9, dict(c='feliz'))], vapor_(5.55),
              [(.62, dict(boD=(20, 0), bocab=(0, 30, 0))), (a + .15, dict(boD=(150, 0), boI=(150, 0), boore=-1), 'd', .1), (b + .1, dict(boD=(20, 0), boI=(20, 0), boore=.4, bofel=1)), *SALTITO(b + .3, 6, .06), (c_ + .6, dict(boD=(132, 70), boI=(132, 70), bofel=0)), (c_ + 1.4, dict(boD=(20, 0), boI=(20, 0)))])
    return dict(K=K, fx=lambda t, C: une(onda(0, t, a + .15, -.35, 0, 1.0), hojas(t, b, (0, .2, 0), (0, 8)), notas(t, b + .2, 3.6, (.45, .95, .35))))

@clip('Toma_mate', 7.4, (1.62, 3.55, 4.75), base=PARADO)
def _(M):
    a, b, c_ = M; BA = dict(BANCO, tronco=EN_TRONCO, escudo=piso_(-.98, .10, y=.618, g=(-7, -8, 0))); MT = lugar('ManoD', (-.030, -.006, .058), (90, 0, 0), 1.12)
    ma = lambda x, y, z, k=0: mano((x, y, z), 'raiz', (-.75, .10, .62), (-.55, .10, -.80), 'agarra', codo=(1, -.75, -.1)); ap = lambda y: ld('I', mano((.250, y, .260), 'raiz', (-.3, -.9, .3), (0, 0, -1), 'plana'))
    MV = lambda x, y, z, g=(0, 0, 0): lugar('raiz', (x, y, z), g, 1.35)
    m0, m1, m2 = (.150, .775, .440), (.070, .925, .590), (.300, 1.400, .230)
    p = lambda q: (q[0] + .074, q[1] - .010, q[2] - .036)
    K = une_k([(0, dict(BA, c='tierno', comis=(.4, .4), mI=ap(.560), mate=MV(*m0), mD=ma(*p(m0)))), (.6, dict(cab=(14, 0, 0), mira=(0, -10))), (.9, dict(c='concentra')), (.95, dict(boca=6)), (1.05, dict(sopla=.9)), (1.3, dict(sopla=0, boca=0))],
              [(a, dict(mate=MV(*m1, g=(8, 0, 0)), mD=ma(*p(m1)), cab=(10, 0, 0), pec=(13, 0, 0), tw=-16, c='sereno', comis=(0, 0), boca=5), 's', .40), (a + .15, dict(cach=(.72, .72)), 's', .2), (a + .55, dict(cach=(.95, .95))), (a + .75, dict(cach=(.72, .72)), 's', .2), (a + 1.1, dict(cach=(1.05, 1.05), boca=0))],
              [(3.20, dict(mate=MV(*m0), mD=ma(*p(m0)), pec=(4, 0, 0), tw=0, cab=(-10, 0, 0), c='sereno', comis=(.8, .8), cach=(.9, .9)), 's', .34)], vapor_(b - .25, .6), [(b + .1, dict(c='feliz', comis=(1, 1), boca=7)), (b + .5, dict(boca=0))],
              [(c_ - .2, dict(mate=MV(*m2, g=(0, 0, 8)), mD=mano((m2[0] + .066, m2[1] - .012, m2[2] - .026), 'raiz', (-.75, .30, .50), (-.55, -.10, -.80), 'agarra', codo=(1, -.4, .1)), cab=(-4, -22, -8), mira=(-10, 10), c='astuto', comis=(.6, .6), tw=-10), 's', .44), (c_ + .75, dict(mate=MV(*m0), mD=ma(*p(m0)), tw=0), 's', .36), (c_ + .5, dict(c='sorpresa')), (c_ + 1.2, dict(c='feliz', comis=(1, 1), boca=10, cab=(-6, -18, -8))), *[(c_ + 1.35 + .16*i, dict(pec=(4 + 4*(i % 2), 0, 0), raiz=(0, -.300 + .008*(i % 2), -.10))) for i in range(7)], (7.2, dict(boca=0))],
              [(.5, dict(bocab=(16, -10, 0))), (3.0, dict(bocab=(6, -20, 0), boD=(60, 40), boI=(60, 40))), (c_ - .15, dict(bo=(.02, -34, 14, 0), bocab=(18, 0, 0), boD=(20, 95), boI=(20, 95)), 's', .3), (c_ + .35, dict(bofel=0)), (c_ + .55, dict(bo=(.05, 0, 0, 0), bocab=(-12, 0, 0), boD=(150, 0), boI=(150, 0), boore=1), 'r', .1), *[(c_ + .7 + .055*i, dict(bo=(.02 + .035*(i % 2), 26*(-1)**i, 0, 0), bocab=(0, 0, 18*(-1)**i)), 's', .05) for i in range(30)]])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, c_ + .55, (.05, 1.98 - .30, .0), .9, .5)), pest=(.5, 4.3))

@clip('Se_rasca', 7.6, (.95, 3.65, 4.40), base=PARADO)
def _(M):
    a, q_, d = M; ZP = -.62; PO = piso_(.02, ZP); ESP = lambda k, x=0.0: dict(raiz=(.05*x, -.10 + .07*k, -.16), cadg=(-9, 0, 5*x), pec=(-9, 0, 0), cad=(0, 0, 0)); F0 = lambda k=0.0, z=0.0: lugar('piso', (.02, .52*math.cos(math.radians(k)) + z, ZP - .52*math.sin(math.radians(k))), (-k, 0, 0))
    P1 = dict(poste1=lugar('piso', (.02, .52, ZP), (0, 0, 0)))
    K = une_k([(0, dict(poste=PO, c='aburrido')), (.35, dict(c='alerta', cab=(0, -26, 0), mira=(-14, 4)), 's', .24), (.6, dict(c='ilusion', comis=(.8, .8), cab=(0, 0, 0), mira=(0, 0)))], [(a, dict(ESP(0), pD=pie(.25, .12, 22), pI=pie(-.25, .12, -22), mD=lado('D', .54, .70, .14, 'floja'), mI=lado('I', .54, .70, .14, 'floja'), cab=(-8, 0, 0), c='sereno', comis=(1, 1)), 's', .34)],
              *[[(a + .20 + .24*i, dict(ESP(1 - (i % 2), .7*math.sin(i*1.7)), cab=(-8, 0, 8*math.sin(i*1.3)), poste=lugar('piso', (.02, 0, ZP), (-2.5*(1 - (i % 2)), 0, 1.6*math.sin(i*1.7)))), 's', .22)] for i in range(7)], [(2.2, dict(lengua=1, boca=10, c='equis', equis=0, parp=1))], *[[(2.70 + .115*i, dict(ESP(1 - (i % 2), .9*math.sin(i*1.7)), cab=(-8, 0, 12*math.sin(i*1.3)), poste=lugar('piso', (.02, 0, ZP), (-4*(1 - (i % 2)), 0, 2.4*math.sin(i*1.7)))), 's', .11)] for i in range(8)],
              [(q_, dict(poste=NADAP, poste0=PO, **P1), 'p', .01), (q_ + .02, dict(c='sorpresa', parp=0, boca=8, lengua=0, comis=(0, 0), raiz=(0, 0, -.16), cadg=(0, 0, 0), pec=(0, 0, 0), cab=(-4, 0, 0)), 'r', .12), (d - .10, dict(poste1=lugar('piso', (.02, .30, ZP - .28), (-72, 0, 0))), 'a', .52), (d, dict(poste1=lugar('piso', (.02, .075, ZP - .34), (-90, 6, 0))), 'l', .10), (d + .08, dict(poste1=lugar('piso', (.02, .110, ZP - .36), (-86, 9, 0))), 'd', .08), (d + .18, dict(poste1=lugar('piso', (.02, .072, ZP - .38), (-90, 11, 0))), 'a', .10)],
              [(d - .05, dict(boca=0, c='susto')), (d + .2, dict(cab=(6, 0, 0), mira=(-18, 0), c='verguenza')), (d + .55, dict(mira=(18, 0))), (d + .9, dict(cab=(0, -40, 0), mira=(-10, -10)), 's', .24), (d + 1.35, dict(cab=(0, 0, 0), mira=(0, 0), c='astuto', comis=(.4, .4), mD=ld('D', mano((.120, .640, -.300), 'Cadera', (-.9, -.2, 0), (0, 0, -1), 'suave', codo=(1, 0, -.6))), mI=ld('I', mano((.100, .600, -.310), 'Cadera', (-.9, -.2, 0), (0, 0, -1), 'suave', codo=(1, 0, -.6)))), 's', .3), (d + 1.5, dict(mira=(0, 20), cab=(-8, 0, 0), boca=5)), *[(d + 1.7 + .22*i, dict(raiz=(.015*(-1)**i, 0, -.16), cab=(-8, 0, 7*(-1)**i))) for i in range(7)]],
              [(a + .1, dict(boD=(95, 0), boI=(95, 0))), *[(a + .3 + .24*i, dict(bo=(0, 0, 0, 9*(-1)**i))) for i in range(10)], (q_ + .05, dict(boore=1, boD=(150, 0), boI=(150, 0), bo=(0, 0, 0, 0))), (d + .3, dict(bo=(0, 180, 0, 0), boD=(20, 0), boI=(20, 0))), (d + 1.0, dict(bo=(0, 180, 0, 0))), (d + 1.3, dict(bo=(0, 0, 0, 0), boore=0)), (d + 1.6, dict(boD=(132, 70), bocab=(24, 0, 0)))])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxCrac', t, q_ + .02, (.30, 1.90, -.30), .8, .6), onda(0, t, d, 0, ZP - .9, 1.1), notas(t, d + 1.6, 7.5, (.12, 1.35, .75)), sudor(t, d + .2, d + 1.4)), pest=(6.9,))

@clip('Levanta_tronco', 7.0, (1.10, 2.10, 3.10, 5.00), base=PARADO)
def _(M):
    r1, r2, r3, d = M; TR = lambda y, z, g=0: lugar('raiz', (0, y, z), (g, 0, 0)); H = lambda l, y, z: ld(l, mano((.430, y - .030, z - .105), 'raiz', (-.2, .15, 1), (0, 1, .35), 'agarra', codo=(.7, -1, -.4))); EN = lambda y, z, g=0: dict(tronco=TR(y, z, g), mD=H('D', y, z), mI=H('I', y, z)); AB, AR = (.600, .400), (.900, .560)
    PE = lambda y, x=0.0: lugar('Bolita', (x, y, .115), (0, 0, 0), 1.0)
    K = une_k([(0, dict(c='concentra', tronco=piso_(0, .52, y=.108), pesa=PE(.075))), (.42, dict(raiz=(0, -.250, -.08), cadg=(24, 0, 0), pec=(16, 0, 0), pD=pie(.27, .04, 24), pI=pie(-.27, .04, -24), mD=ld('D', mano((.430, .330, .500), 'raiz', (-.1, -.4, 1), (0, -.3, -1), 'agarra')), mI=ld('I', mano((.430, .330, .500), 'raiz', (-.1, -.4, 1), (0, -.3, -1), 'agarra')), cab=(12, 0, 0)), 's', .34), (.80, dict(EN(*AB), raiz=(0, -.03, 0), cadg=(-3, 0, 0), pec=(-2, 0, 0), c='esfuerzo', boca=8, cab=(4, 0, 0)), 's', .30)],
              *[[(r - .05, dict(boca=0, c='concentra')), (r + .32, dict(EN(*AR), cadg=(-6, 0, 0), pec=(-4, 0, 0), c='esfuerzo', boca=9), 's', .34), (r + .72, dict(EN(*AB), cadg=(-2, 0, 0), pec=(-1, 0, 0)), 's', .32)] for r in (r1, r2)],
              [(r3 + .30, dict(EN(.700, .480), cadg=(-4, 0, 0)), 's', .30), (r3 + .1, dict(boca=10, c='esfuerzo'))], *[[(r3 + .36 + .07*i, dict(EN(.700 + .14*min(1, i/14) + .012*(i % 2), .480 + .06*min(1, i/14)), cab=(4, 0, 3*(-1)**i), raiz=(.008*(-1)**i, -.03, 0)), 's', .06)] for i in range(18)], [(4.72, dict(c='mareo', boca=12))],
              [(4.78, dict(mD=ld('D', mano((.46, .86, .50), 'raiz', (.2, .2, 1), (0, 1, 0), 'abierta')), mI=ld('I', mano((.46, .86, .50), 'raiz', (.2, .2, 1), (0, 1, 0), 'abierta')), tronco=TR(.80, .52)), 's', .06), (d, dict(tronco=piso_(0, .150, y=.225, g=(0, 6, 5))), 'a', .22), (d + .02, dict(c='equis', boca=22, cab=(-22, 0, 0)), 'd', .06), (d + .22, dict(tronco=piso_(0, .56, y=.108, g=(120, 8, 0)), raiz=(-.05, .02, -.04)), 's', .20)],
              *[[(d + .30 + .30*i, dict(raiz=(-.10, .10, -.10 - .03*i), pD=pata((.30, .36, .33), (.3, .2, 1), (0, -1, .3), rod=(.4, .3, 1)), pI=pie(-.11, -.03*i, -6, 20, .08), mD=mano((.36, .46, .34), 'raiz', (-.4, -.7, .4), (-.4, .3, -.6), 'suave'), mI=mano((-.60, 1.05, .10), 'raiz', (-.8, .6, .1), (0, -.3, 1), 'abierta')), 'd', .13), (d + .44 + .30*i, dict(raiz=(-.10, -.03, -.13 - .03*i), pI=pie(-.11, -.03 - .03*i, -6)), 'a', .13)] for i in range(4)], [(d + .5, dict(c='llora', boca=10)), (6.55, dict(boca=6))],
              *[[(r + .32, dict(pesa=PE(.300), boD=(150, 20), boI=(150, 20)), 's', .30), (r + .72, dict(pesa=PE(.095), boD=(60, 60), boI=(60, 60)), 's', .30)] for r in (r1, r2)], *[[(r3 + .2 + .28*i, dict(pesa=PE(.300, .06), boD=(150, 20), boI=(20, 0)), 's', .13), (r3 + .34 + .28*i, dict(pesa=PE(.110, .06), boD=(60, 60)), 's', .13)] for i in range(5)], [(4.6, dict(bofel=1)), (d + .05, dict(bofel=0, boore=1, pesa=PE(.095)), 'd', .08), (d + .6, dict(boD=(132, 70), pesa=NADA, bocab=(20, 0, 0)))])
    return dict(K=K, fx=lambda t, C: une(sudor(t, r2, r3 + 1.6), palabra_('FxBum', t, d + .01, (1.00, 1.10, -.30), .75, .5), golpe(0, t, d, (.10, .22, .30), .9), lagrimas(t, d + .5, 6.9), rubor(t, r3 + .3, 4.8)))

@clip('La_mosca', 6.6, (2.95, 4.62), base=DESC)
def _(M):
    a, b = M; BI = ((-21, -17), (21, -17)); AT = lambda p: mano(p, 'raiz', (-.5, .4, .8), (-.3, -1, 0), 'plana', codo=(1, -.2, -.3)); ALZA = lugar('raiz', (-.10, 1.42, .52), (62, -6, 0)); PEGA = lugar('raiz', (-.02, 1.33, .46), (84, -4, 0)); DO = lambda l: ld(l, mano((.330, -.10, -.060), 'Escudo', (-.5, .6, -.2), (-.7, 0, .6), 'agarra', codo=(1, .2, -.3)))
    K = une_k([(0, dict(c='aburrido')), (.45, dict(ore=((40, 20), (0, 0)))), (.6, dict(ore=((0, 0), (0, 0)))), (.8, dict(ore=((0, 0), (40, 20)))), (.95, dict(ore=((0, 0), (0, 0)), c='alerta')), (.7, dict(menea=1.8)), (1.2, dict(cab=(-4, 18, 0), mira=(12, 6)), 's', .2), (1.6, dict(cab=(-4, -16, 0), mira=(-14, 8)), 's', .2)],
              [(1.98, dict(cab=(2, 0, 0), c='sorpresa', mira=BI, menea=.2), 's', .16), (2.25, dict(c='enojo', mira=BI)), (2.6, dict(mD=AT((.52, 1.36, .36)), pec=(-3, 0, 0)), 's', .40), (a, dict(mD=AT((.300, 1.130, .600)), pec=(12, 0, 0), tw=-26, cab=(12, 30, 0)), 'A', .12), (a + .02, dict(c='equis', boca=10)), (a + .24, dict(mD=lado('D'), tw=0, pec=(3, 0, 0), cab=(4, 0, 0), boca=0, c='enojo', mira=(0, 8)), 's', .22)], vapor_(a + .4),
              [(3.6, dict(cab=(-10, 14, 0), mira=(10, 14)), 's', .2), (3.9, dict(cab=(-10, -12, 0), mira=(-10, 14)), 's', .2), (4.12, dict(escudo=esc(-.36, .92, .52, 0, -14, 0), c='furia', llama=0), 's', .24), (4.40, dict(escudo=ALZA, mD=DO('D'), mI=DO('I'), cab=(-6, 0, 0), pec=(-8, 0, 0), cadg=(-4, 0, 0), boca=14), 's', .26), (b, dict(escudo=PEGA, pec=(4, 0, 0), cadg=(3, 0, 0), cad=(0, -.05, 0), cab=(8, 0, 0)), 'A', .12), (b + .03, dict(c='equis', boca=6)), (b + .10, dict(escudo=dict(ALZA, g=(70, -6, 0))), 'd', .08)],
              [(b + .45, dict(escudo=DE_LADO, mI=MLADO, mD=lado('D'), pec=(3, 0, 0), cadg=(0, 0, 0), cad=(0, -.015, 0)), 's', .34), (b + .40, dict(c='mareo', boca=8, lengua=.7)), *[(b + .6 + .24*i, dict(cab=(4, 0, 13*(-1)**i), cadg=(0, 0, 3*(-1)**i))) for i in range(5)], (6.45, dict(c='aburrido', cab=(4, 0, 0), boca=0, lengua=0, cadg=(0, 0, 0), mira=(0, 16)))],
              [(.6, dict(bocab=(0, 40, 0))), (1.2, dict(bocab=(0, -30, 0))), (2.0, dict(bocab=(22, 0, 0), boD=(25, 95))), (a, dict(boD=(150, 0), boI=(150, 0), boore=1), 'd', .1), (a + .5, dict(boD=(20, 0), boI=(20, 0), boore=0)), (4.40, dict(boore=-1, bocab=(-20, 0, 0))), (b - .06, dict(bo=(-.17, 0, 0, 0)), 'a', .1), (5.4, dict(bo=(0, 0, 0, 0), boore=0, bocab=(20, 0, 0))), (6.0, dict(boD=(132, 70)))])
    NZ, HE = V(0, 1.245, .690), V(0, 1.700, .372)
    def mosca(t, C):
        c = C[0]; R, f = c.espacio('Cabeza'); n, h = f(NZ), f(HE); a_ = t*5.2; air = lambda k=1.0: V(math.sin(a_)*.36*k, 1.52 + .10*math.sin(t*7.3) + .10*math.sin(t*2.1), .45 + math.cos(a_)*.30*k)
        u1, u2 = sube(t, 1.72, 1.96), sube(t, a - .10, a + .10); u3 = sube(t, 5.05, 5.40); p = air()*(1 - u1) + n*u1; p = p*(1 - u2) + air()*u2; p = p*(1 - u3) + h*u3; q = max(u1*(1 - u2), u3)
        return {'FxMosca0': dict(p=p, g=(0, math.degrees(a_)*(1 - q) + 20*q, 22*math.sin(t*(31 if q < .9 else 0))), s=2.1)}
    return dict(K=K, fx=lambda t, C: une(mosca(t, C), impacto(0, t, a, (.26, 1.16, .68), .8, 2), palabra_('FxPoc', t, a + .01, (.40, 1.60, .60), 1.0, .5), palabra_('FxTonk', t, b + .01, (.42, 1.75, .40), 1.1, .6), golpe(1, t, b, (-.02, 1.50, .55), 1.0), aturdido(t, b + .35, 6.35, 'Cabeza', (0, 1.72, .30), .26)))

@clip('La_foto_del_peloton', 7.6, (.85, 1.95, 3.70, 5.30), base=PARADO)
def _(M):
    b0, b1, l_, ab = M; EB = lugar('raiz', (0, .700, .930), (80, 180, 0)); BO_ = lambda l: ld(l, mano((-.405, .430, -.012), 'Escudo', (.1, -1, -.1), (.95, 0, .3), 'agarra', codo=(1, -.6, -.3)))
    # el escudo queda acostado sobre las rodillas, con las fotos para arriba; Bolita camina encima y las muestra
    def EN(x, y, yaw, **k): return lugar('Escudo', (x, y, -.024), (10, yaw, 0), 1.0, 'raiz', **k)
    K = une_k([(0, dict(SENTADO, escudo=EB, mI=BO_('I'), mD=BO_('D'), cab=(16, 0, 0), pec=(10, 0, 0), c='tierno', comis=(.6, .6), mira=(0, -14)))], [(b0 + .3, dict(c='feliz', comis=(1, 1), mira=(8, -14), cab=(17, 8, 4)), 's', .3), (b1 + .25, dict(c='ilusion', cab=(17, -10, -4), mira=(-8, -14)), 's', .3), (2.95, dict(c='triste', cab=(20, 6, 8), comis=(-.4, -.4), mira=(4, -14)), 's', .4), (l_, dict(c='llora', boca=5)), (l_ + .45, dict(mD=ld('D', mano((.150, 1.190, .555), 'Cabeza', (-.7, .5, -.1), (-.2, 0, -1), 'suave', codo=(1, -.5, .1))), cab=(14, 0, -6)), 's', .34)], *[[(l_ + .60 + .13*i, dict(mD=ld('D', mano((.150 + .020*(-1)**i, 1.190, .555), 'Cabeza', (-.7, .5, -.1), (-.2, 0, -1), 'suave', codo=(1, -.5, .1)))))] for i in range(5)],
              [(ab, dict(mD=BO_('D'), cab=(16, 6, -8), c='sereno', comis=(1, 1), boca=0, mira=(0, 0)), 's', .40), *[(ab + .35 + .36*i, dict(cab=(16, 6, -8 + 8*(i % 2)))) for i in range(5)]],
              [(0, dict(bocab=(22, 0, 0), tapa=1)), (b0 - .34, dict(bolita=PUESTO, bo=(-.05, 0, 0, 0))), (b0 - .33, dict(bo=(0, 0, 0, 0))), (b0, dict(bolita=dict(EN(.215, .035, 40), arco=.30)), 's', .34), (b0 + .2, dict(boI=(25, 95), boD=(20, 0), bocab=(8, -30, 0), boore=1)), *[(b0 + .3 + .18*i, dict(boI=(25, 95 - 25*(i % 2)))) for i in range(4)], (b1 - .28, dict(bolita=EN(.215, .035, 40))), (b1, dict(bolita=dict(EN(-.150, .080, 24), arco=.12)), 's', .28), (b1 + .15, dict(boD=(150, 0), boI=(150, 0), bofel=1, bocab=(-6, 20, 0)), 'r', .16)], SALTITO(b1 + .3, 3, .05),
              [(3.2, dict(bofel=0, boore=-.6, boD=(20, 0), boI=(20, 0), bocab=(-20, 0, 8))), (ab - .75, dict(bolita=EN(-.150, .080, 24))), (ab - .42, dict(bolita=dict(EN(.140, .260, 160), arco=.06)), 's', .33), (ab, dict(bolita=lugar('Cabeza', (.200, .905, .640), (0, 62, 14), 1.0, arco=.05)), 's', .30), (ab + .1, dict(bofel=1, boD=(20, 20), boI=(80, 0), bocab=(-4, 0, 14)))])
    return dict(K=K, fx=lambda t, C: une(lagrimas(t, l_ - .3, l_ + 1.1, 1.0), corazones_(t, ab + .3, (.05, 1.32, .55), 1.6, 4, .26), rubor(t, ab, 7.5)), pest=(1.3, 2.75))

@clip('Se_estrella', 6.0, (1.42,))
def _(M):
    from bisonte_ataques import CARGA, pasos, trote, avisa
    h, = M; ZP = 1.62; PO = lambda k=0.0: NADAP if JUEGO else lugar('piso', (0, 0, ZP), (k, 0, 0)); Z0 = -1.10; ZC = .56; ATR = lambda l: ld(l, mano((.430, .640, -.200), 'raiz', (.3, -.5, -1), (0, -1, 0), 'plana', codo=(1, 0, -.5)))
    K = une_k([(0, dict(bis(0, Z0), poste=PO(), c='enojo')), (.42, dict(CARGA, c='furia', boca=0), 's', .30)], avisa(.24), vapor_(.36), pasos(.62, h - .04, Z0, ZC, 4, x=.17, arco=.13), trote(.62, h - .04, 4), [(.62, dict(raiz=(0, 0, Z0))), (h, dict(raiz=(0, 0, ZC)), 'a', None), (.8, dict(viento=1.1)), (h + .02, dict(viento=0)), (.9, dict(boca=20)), (h - .1, dict(boca=20))],
              [(h + .02, dict(c='equis', poste=PO(9), cab=(20, 0, 0), cad=(0, -.13, -.05), boca=6), 'd', .03), (h + .12, dict(poste=PO(-6)), 's', .09), (h + .22, dict(poste=PO(3)), 's', .09), (h + .32, dict(poste=PO(0)), 's', .09), (h + .26, dict(raiz=(0, 0, ZC - .16), cadg=(-6, 0, 0), pec=(-6, 0, 0), cab=(-10, 0, 0), cad=(0, -.02, 0), mD=mano((.60, 1.06, .22), 'raiz', (.6, .6, .5), (0, 0, 1), 'abierta'), pD=pie(.24, ZC - .20, 30), pI=pie(-.24, ZC + .02, -20)), 's', .22)],
              [(h + .52, dict(cadg=(6, 0, 8), raiz=(.06, 0, ZC - .24))), (h + .74, dict(cadg=(-4, 0, -8), raiz=(-.06, 0, ZC - .30), pD=pie(.27, ZC - .34, 30, arco=.05))), (h + .98, dict(raiz=(0, -.455, ZC - .46), cadg=(-10, 0, 0), pec=(4, 0, 0), pD=pie(.29, ZC - .06, 28, -34), pI=pie(-.29, ZC - .02, -28, -34), mD=ATR('D'), mI=ATR('I'), escudo=piso_(-.98, ZC - .30, y=.618, g=(-10, -14, 4))), 'a', .22), (h + 1.08, dict(raiz=(0, -.405, ZC - .47)), 'd', .08), (h + 1.18, dict(raiz=(0, -.455, ZC - .47)), 'a', .09)],
              [(h + .80, dict(c='mareo', visor=.45, faro=-1, cola=0)), *[(h + 1.3 + .30*i, dict(cab=(6, 0, 14*(-1)**i), pec=(4, 0, 4*(-1)**i))) for i in range(6)], (4.44, dict(c='enojo', cab=(0, 0, 0), pec=(4, 0, 0))), *[(4.5 + .08*i, dict(cab=(0, 22*(-1)**i, 0)), 's', .075) for i in range(5)], (4.95, dict(cab=(0, 0, 0), visor=0, faro=0))],
              [(5.20, dict(raiz=(0, -.22, ZC - .40), cadg=(26, 0, 0), pec=(12, 0, 0), pD=pie(.24, ZC - .48, 30), pI=pie(-.24, ZC - .26, -6), mD=mano((.44, .42, .30), 'raiz', (.1, -1, .3), (-1, 0, 0), 'puno'), c='esfuerzo'), 's', .26), (5.60, dict(bis(0, ZC - .32), **GDIA, c='verguenza', comis=(.4, .4)), 's', .34), (5.95, dict(c='serio', comis=(0, 0)))],
              MANDA(.30), [(h, dict(boD=(150, 0), boI=(150, 0), boore=-1, bocab=(0, 0, 0)), 'd', .1), (h + .06, dict(bo=(0, 0, 38, 0)), 'd', .08), (h + .4, dict(bo=(0, 0, -20, 0))), (h + .7, dict(bo=(0, 0, 0, 0), boD=(20, 0), boI=(20, 0))), *[(h + 1.0 + .3*i, dict(bocab=(0, 0, 26*(-1)**i))) for i in range(7)], (4.6, dict(bocab=(0, 0, 0), boore=0)), (5.1, dict(boD=(132, 70), bocab=(20, 0, 0)))])
    return dict(K=K, fx=lambda t, C: une(linea(t, .14, h, (0, Z0 + .9), (0, ZP), .85, 'FxFranja'), impacto(0, t, h, (0, .95, ZP - .15), 1.7, 1), onda(1, t, h, 0, ZP - .2, 1.6), palabra_('FxBum', t, h + .01, (.35, 1.95, ZP - .2), 1.0, .7), aturdido(t, h + .55, 4.45, 'Cabeza', (0, 1.72, .30), .27)))

@clip('Victoria', 7.0, (.95, 3.05, 4.10), base=None)
def _(M):
    a, p, s_ = M; UP = lambda k=0: esc(-.300, 1.500 + .05*k, .260, -14, -10, 8); MU = mano((0, 0, -.068), 'Escudo', (.80, -.05, .60), (.60, .05, -.80), 'agarra', codo=(-1, .2, -.3)); PU = lambda k=0: mano((.480, 1.420 + .06*k, .100), 'raiz', (0, 1, .1), (-1, 0, .2), 'puno', codo=(1, .1, -.2)); CO = lambda l: ld(l, mano((.115, .980, .520), 'raiz', (-.75, .62, .15), (-.3, 0, -1), 'suave', codo=(1, -.6, 0)))
    K = une_k([(0, dict(c='serio')), (.45, dict(cad=(0, -.13, 0), cadg=(14, 0, 0), pec=(10, 0, 0), c='ilusion', escudo=esc(-.40, .74, .50, 6, -20, 4)), 's', .3), (a, dict(cad=(0, .01, 0), cadg=(-5, 0, 0), pec=(-8, 0, 0), tw=0, raiz=(0, .05, 0), escudo=UP(), mI=MU, mD=PU(), cab=(-26, 0, 0), pD=pie(.27, .02, 26), pI=pie(-.27, .02, -26)), 'r', .38), (a + .02, dict(c='feliz', boca=26, comis=(1, 1))), (a + .16, dict(raiz=(0, 0, 0)), 'a', .12)],
              *[[(1.60 + .36*i, dict(raiz=(.05*(-1)**i, .04, 0), cadg=(0, 0, 8*(-1)**i), cab=(-14, 0, -9*(-1)**i), escudo=UP(1), mD=PU(1), **{('pD' if i % 2 else 'pI'): pie(.27 if i % 2 else -.27, .02, 26 if i % 2 else -26, 0, .12)}), 'd', .16), (1.78 + .36*i, dict(raiz=(.05*(-1)**i, 0, 0), escudo=UP(), mD=PU(), **{('pD' if i % 2 else 'pI'): pie(.27 if i % 2 else -.27, .02, 26 if i % 2 else -26)}), 'a', .14)] for i in range(3)], [(2.6, dict(boca=0))],
              [(p - .30, dict(escudo=lugar('raiz', (-.86, .98, .12), (-4, -8, 0)), raiz=(0, .02, 0), cadg=(0, 0, 0)), 's', .24), (p, dict(escudo=PLANTADO, cad=(0, -.12, 0), pec=(6, 0, 0), cab=(6, 0, 0), raiz=(0, 0, 0)), 'A', .12), (p + .04, dict(c='orgullo', comis=(.6, .6)))],
              [(3.62, dict(mI=lado('I'), mD=lado('D'), cad=(0, -.015, 0), pec=(3, 0, 0), pD=PARADO['pD'], pI=PARADO['pI'], cab=(0, 0, 0)), 's', .3), (3.44, dict(fundaD=dict(FUNDA['D'], arco=.25), fundaI=dict(FUNDA['I'], arco=.25)), 's', .34), (3.5, dict(c='sorpresa', mira=(0, 14)))],
              [(s_, dict(mD=CO('D'), mI=CO('I'), c='tierno', comis=(1, 1), mira=(0, 0), cab=(2, 0, 10)), 's', .32), *[(s_ + .25 + .30*i, dict(cadg=(0, 16*(-1)**i, 5*(-1)**i), cad=(.030*(-1)**i, -.030*(i % 2) - .015, 0), cab=(2, 0, -11*(-1)**i), pec=(3, -14*(-1)**i, 0)), 's', .28) for i in range(8)], (4.9, dict(c='feliz')), (6.6, dict(cadg=(0, 0, 0), pec=(3, 0, 0), c='verguenza', cab=(8, 16, 8), mira=(14, 0)), 's', .3)],
              *[SALTITO(a + .1, 8, .07)], [(3.2, dict(boD=(20, 0), boI=(20, 0))), (3.5, dict(boore=1, bofel=0)), (s_ + .2, dict(bofel=1))], *[[(s_ + .25 + .30*i, dict(bo=(.02*(i % 2), 24*(-1)**i, 0, 10*(-1)**i), boD=(120 if i % 2 else 20, 0), boI=(20 if i % 2 else 120, 0)), 's', .26)] for i in range(8)])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxMuu', t, a + .02, (.15, 2.12, .20), 1.0, 1.1), *[onda(i, t, q, 0, .1, .8) for i, q in enumerate((a + .16, 1.96))], onda(2, t, p, -.98, .08, 1.0), corazones_(t, s_ + .15, (0, 1.66, .35), 1.6, 4, .28), rubor(t, 5.0, 6.95)), pest=(3.75, 6.3))

CAIDO = dict(raiz=(0, -.30, .30), gir=(86, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cin=(0, 0, 0), tw=0, cab=(-16, 66, 10), flojo=0, cae=1, mD=mano((.56, 1.18, .12), 'raiz', (.3, 1, 0), (0, 0, 1), 'floja', codo=(1, -.2, 0)), mI=mano((-.56, 1.02, .12), 'raiz', (-.4, 1, 0), (0, 0, 1), 'floja', codo=(-1, -.2, 0)), pD=pata((.24, .13, -.05), (.4, -1, -.2), (0, -.2, -1), rod=(.3, 0, 1)), pI=pata((-.24, .13, -.05), (-.3, -1, -.2), (0, -.2, -1), rod=(-.3, 0, 1)))
B_PISO = piso_(1.02, .98, 26); ECHADO = lugar('piso', (-1.02, .110, .30), (90, 8, 0)); BAN = lambda g: lugar('Bolita', (.088, .180, .066), (0, 0, g), 1.25)
@clip('Muerte', 8.2, (.05, 2.75, 4.35, 4.95), base=None)
def _(M):
    h, sa, ca, e_ = M; CL = esc(-.24, .600, .78, 4, 0, 0); TOP = lambda l: ld(l, mano((.170, .585, -.020), 'Escudo', (-.3, .2, 1), (0, -1, 0), 'agarra', codo=(1, -.2, -.5))); BM = lambda y=0.0: lugar('ManoD', (0, -.02, .05), (-90, 0, 0)); LL = lambda p, d, n: mano(p, 'raiz', d, n, 'suave', codo=(1, -.3, -.1)); PLA = piso_(-.98, .20, y=.618, g=(-3, -6, 0))
    K = une_k([(0, dict(c='serio')), (h + .05, dict(c='dolor', cab=(-24, 12, 0), pec=(-12, 0, 0), raiz=(0, 0, -.06), boca=16, ore=((50, 0), (50, 0))), 'd', .06), (.40, dict(cab=(12, 0, 0), pec=(12, 0, 0), raiz=(.05, -.03, -.08), pI=pie(-.24, -.16, -20, arco=.04), boca=4, c='triste'), 's', .26), (.78, dict(raiz=(-.04, -.03, -.04), cadg=(8, 0, 6), pD=pie(.25, .06, 24, arco=.04)), 's', .28), (.95, dict(escudo=CL, mI=TOP('I'), mD=TOP('D'), tw=0, cad=(0, -.14, .0), cadg=(22, 0, 0), pec=(16, 0, 0), raiz=(0, 0, -.04), cab=(14, 56, 0)), 's', .28)],
              [(1.35, dict(cad=(0, -.18, -.02))), (1.62, dict(cad=(0, -.12, .0), c='esfuerzo', cab=(8, 54, 0))), (1.95, dict(cad=(0, -.20, -.02), c='triste', cab=(14, 56, 8)))], vapor_(1.4, .7),
              [(2.20, dict(c='alerta', cab=(-4, 50, 0), mira=(14, 16)), 's', .24), (2.45, dict(mD=LL((.300, 1.500, .060), (-.8, .3, -.3), (0, 1, 0)), escudo=PLA, mI=lado('I', .60, .84, .20, 'plana'), raiz=(0, -.06, -.04), cad=(0, -.10, 0), cadg=(6, 0, 0), pec=(6, 0, 0)), 's', .32), (2.46, dict(bolita=PUESTO)), (sa + .02, dict(bolita=lugar('ManoD', (0, .0, .0), (0, 0, 0), 1.0, 'raiz', arco=.05)), 's', .24), (sa, dict(c='tierno', cab=(4, 14, 0), mira=(6, 0)))],
              [(3.25, dict(mD=LL((.560, .420, .560), (.3, -.5, .8), (0, 1, 0)), raiz=(.06, -.220, -.02), cad=(0, 0, 0), cadg=(26, 8, 0), pec=(16, 0, 0), cab=(30, 26, 0), mira=(6, -14), pD=pie(.27, .04, 26), pI=pie(-.27, -.06, -14)), 's', .42), (3.27, dict(bolita=lugar('ManoD', (0, .0, .0), (0, 0, 0), 1.0, 'raiz'))), (3.42, dict(bolita=dict(B_PISO, arco=.10)), 's', .16), (3.60, dict(mD=LL((.70, .72, .52), (.4, -.2, .9), (0, -1, 0)), comis=(.8, .8)), 's', .2), *[(3.72 + .12*i, dict(mD=LL((.70, .72 - .04*(i % 2), .52), (.4, -.2, .9), (0, -1, 0)))) for i in range(4)]],
              [(ca - .16, dict(mD=lado('D', .55, .66), raiz=(0, -.05, -.05), cadg=(0, 0, 0), pec=(-2, 0, 0), cab=(-8, 0, 0), c='sereno', comis=(.7, .7), pD=pie(.24, 0, 20), pI=pie(-.24, 0, -20)), 's', .34), (ca + .10, dict(cae=0, gir=(0, 0, 0)), 'l'), (ca + .16, dict(gir=(5, 0, 0)), 'l', .2), (e_ - .02, dict(cae=1), 's', .12), (e_, dict(CAIDO, bota=0), 'a', .44), (e_ + .09, dict(bota=.06), 'd', .09), (e_ + .20, dict(bota=0), 'a', .10), (e_ + .12, dict(c='equis', boca=9, lengua=1, comis=(0, 0), faro=-1))], [(e_ + .4, dict(cola=.6, menea=.0), 's', .3), (e_ + .95, dict(cola=0), 's', .3)],
              [(5.55, dict(escudo=dict(PLA)), 's'), (5.98, dict(escudo=ECHADO), 'A', .42), (6.06, dict(escudo=dict(ECHADO, p=(-1.02, .150, .34), g=(86, 10, 0))), 'd', .08), (6.15, dict(escudo=dict(ECHADO, p=(-1.02, .110, .34), g=(90, 11, 0))), 'a', .09)],
              [(h + .05, dict(boore=-1, boD=(150, 0), boI=(150, 0))), (1.0, dict(boD=(20, 0), boI=(20, 0), bocab=(24, 0, 0))), (sa, dict(bocab=(0, 0, 0), boD=(150, 0), boI=(150, 0))), (3.5, dict(boD=(20, 0), boI=(20, 0), bocab=(-22, -20, 0), boore=0)), (ca + .1, dict(bocab=(-10, -30, 0), boore=1)), (e_, dict(bo=(.08, -40, 0, 0), boD=(150, 0), boI=(150, 0), boore=-1), 'd', .1), (e_ + .24, dict(bo=(0, -40, 0, 0)), 'a', .12), (e_ + .7, dict(boD=(132, 70), boI=(132, 70), bocab=(26, 0, 0)), 's', .24)],
              [(6.4, dict(bandera=dict(BAN(0), s=.002))), (6.62, dict(bandera=BAN(10), boD=(120, 40), boI=(20, 0), bocab=(6, 20, 0), bo=(0, 0, 0, 0)), 'r', .22), *[(6.85 + .24*i, dict(bandera=BAN(26*(-1)**i), boD=(120 + 14*(-1)**i, 40)), 's', .23) for i in range(6)]])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (.04, 1.20, .74), 1.6), onda(0, t, .95, 0, .60, .7), sudor(t, 1.3, 2.3), corazones_(t, 3.62, (.95, .60, .98), 1.0, 3, .14), onda(1, t, e_, 0, .85, 1.9, .5), palabra_('FxBum', t, e_ + .01, (.55, 1.15, .9), 1.1, .7), onda(2, t, 5.98, -1.0, .4, 1.0), palabra_('FxTonk', t, 5.99, (-1.0, .75, .5), .9, .5), nube_triste(t, 6.9, 8.22, (1.02, .66, .96))))
@clip('Derrotado_loop', 2.4)
def _(M):
    def ex(t, q): a = TAU*t/2.4; k = math.sin(TAU*t/.80); return {'+aire': 1.2*math.sin(a), 'bandera': [(1.0, BAN(24*k))], 'boD': (120 + 14*k, 40), 'boI': (20, 0), 'bocab': (8 + 4*math.sin(a), 20, 0), 'bo': (.004*math.sin(a), 0, 0, 0), 'menea': .1}
    return dict(K=[(0, dict(CAIDO, c='equis', lengua=1, boca=9, faro=-1, bota=0, ore=((50, 0), (50, 0)), bolita=B_PISO, escudo=dict(ECHADO, p=(-1.02, .110, .34), g=(90, 11, 0))))], extra=ex, fx=lambda t, C: nube_(t, 2.4, (1.02, .66, .96)), vive=0)
def nube_(t, T, p):
    o = dict(FxNube=dict(p=np.asarray(p, float) + Y*.012*math.sin(TAU*t/T), g=(0, 30, 3*math.sin(TAU*t/T)), s=1.25))
    for i in range(6): v = (t*5/T + i*.37) % 1.0; o[f'FxGota{i}'] = dict(p=np.asarray(p, float) + V(.045*(i - 2.5), -.06 - .30*v, .03*math.sin(i*2)), s=1.1*min(1, (1 - v)/.1))
    return o

# ------------------------------------------------------------------------------ armar
def recluta():
    """El rival de práctica viene avisado: trae un cartel en la espalda que dice «NO EMPUJAR»."""
    import recluta as Q, bisonte as B; from prismas import rgb, mz; m = Q.construir(); m.en('Torax'); c = V(0, .845, -.155); n = uni(V(0, .12, -1)); la = V(-1, 0, 0); up = uni(np.cross(n, la)); m.caja(c, la, up, n, (.128, .082, .008), rgb('#d9b27c'), 'Tela', b=.12, jit=.02); m.caja(c + n*.007, la, up, n, (.116, .070, .003), rgb('#f3dcae'), 'Tela', b=.1, jit=.01)
    for tx, y in (('NO', .036), ('EMPUJAR', -.030)): B.escribe(m, lambda a, b, y=y: c + n*.0125 + la*a + up*(b + y), tx, .046, .024, .0325, .0036, rgb('#c5352c'), 'Tela')
    m.tubo([c + la*.10 + up*.08, V(-.085, .955, -.02), V(-.060, .93, .10)], [.0045]*3, rgb('#7a5638'), 'Tela', n=4); m.tubo([c - la*.10 + up*.08, V(.085, .955, -.02), V(.060, .93, .10)], [.0045]*3, rgb('#7a5638'), 'Tela', n=4); return Q.montar(m)
def clips(solo=None):
    out = []
    for n, (T, f, b) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); ex = d.get('extra'); p = actuar(L, d['K'], ex, d.get('fx'), d.get('base', b), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0)); out.append(Clip(n, T, p))
    return out
def todos(solo=None): import bisonte_ataques as A; return clips(solo) + A.clips(solo)
def animar(m, solo=None):
    mr = recluta(); hornear(m, mr, todos(solo)); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from bisonte_ataques import IMP; import bisonte_ataques2; return dict(MARCAS, **IMP)
