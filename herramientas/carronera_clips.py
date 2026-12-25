"""Clips de la Hiena Carroñera: esperas, paseos y emociones. Los ataques están en carronera_ataques.py y carronera_ataques2.py.

Quién es: la caudilla de una horda que no existe. Donde otros ven chatarra, ella ve un soldado: Balde, Colador y Escoba son su ejército, y les pasa lista, les
sirve sopa, los remienda y duerme abrazada a ellos. Tizón, el murciélago que se cree dragón, toca el tambor; ella le enciende el fuego a escondidas.
"""
import math
import numpy as np
from marcial import *
import carronera_cuerpo as L
from carronera_cuerpo import *
from carronera_fx import *
from carronera_ataques import hi, late, izq, der, ruge, risa_, jadea, une_k, HOMBRO_, TI_FELIZ, TI_VUELA, TI_SUSTO, SENTADA, pies_sentada, YS, POSE, MD0, MI0, B, piso_
from carronera_ataques2 import CLAVADA, EN_OLLA

CLIPS, MARCAS = {}, {}
def clip(nombre, T, marcas=(), base=None):
    """T y marcas en golpes de tambor (medio segundo)."""
    def dec(f): CLIPS[nombre] = (round(T*B, 4), f, base); MARCAS[nombre] = tuple(round(q*B, 4) for q in marcas); return f
    return dec
CADERA_I = mano((-.345, .800, .150), 'raiz', (.6, -.3, .3), (.6, 0, -.6), 'puno', codo=(-1, .1, -.5))
CUELGA_D = der(.56, .66, .12, (.10, -1, .22), (-1, 0, .1), 'garra', codo=(.9, -.2, -.6)); CUELGA_I = izq(-.56, .66, .12, (-.10, -1, .22), (1, 0, .1), 'garra', codo=(-.9, -.2, -.6))
QUIETA = dict(cad=(0, -.060, -.030), cadg=(6, 0, 0), cin=(9, 0, 0), pec=(12, 0, 0), tw=4, cab=(0, 0, 0))
PARADA = dict(QUIETA, pD=GUARDIA['pD'], pI=GUARDIA['pI'], mD=HOMBRO_, mI=CADERA_I)
def calma(t, d=.40, x=0, z=0, yaw=0, **e): return [(t, dict(dict(hi(x, z, yaw), **QUIETA), mD=HOMBRO_, mI=CADERA_I, **e), 's', d)]
SO = {'bal': 'bq', 'col': 'cq', 'esc': 'eq'}
def ojos(t, *K):
    v = K[0][1]
    for a, b in zip(K, K[1:]):
        if t >= b[0]: u = lim((t - b[0])/.08); v = tuple(np.array(a[1], float)*(1 - u) + np.array(b[1], float)*u)
    return v
def TI_PENA(t, d=.9): return [(t, dict(tceja=-1, tcab=(24, 0, 0), tala=(.05, .05), tore=.8), 's', .25), (t + d, dict(tceja=.4, tcab=(0, 0, 0), tala=(.12, .12), tore=0), 's', .25)]
def TIZON_VA(*P, g=lambda t: (0, 0, 0), s=1.0):
    """Tizón volando por el aire: P = (segundo, punto)."""
    def f(c): t = c.q_t; return ks(t, *P) + V(.02*math.sin(t*7), .035*math.sin(t*9), 0), giro(*g(t)), s
    return f
GIRA3 = lambda t, T, n=2, en='Cabeza', y=1.93, r=.25, s=1.15: {f'FxGiro{i}': dict(p=V(math.sin(TAU*(t*n/T + i/5))*r, y + .022*math.sin(TAU*t/T*2 + i*2), math.cos(TAU*(t*n/T + i/5))*r + .05), en=en, gira=False, g=(0, 0, t*TAU/T*57.3*2 + 72*i), s=s) for i in range(5)}

# ============================================================================== estar y moverse
@clip('Idle_loop', 16, base=PARADA)
def _(M):
    T = 16*B
    def ex(t, q):
        a = TAU*t/T; r = 2*a; m = ojos(t, (0, (0, 0)), (1.0, (-15, 2)), (2.3, (14, 0)), (3.6, (0, -10)), (4.7, (0, 0)), (5.7, (-8, 4)), (6.7, (0, 0))); o1 = pulso(t, .9, .98, 1.1, 1.2); o2 = pulso(t, 2.2, 2.28, 2.4, 2.5); hu = pulso(t, 3.4, 3.55, 4.4, 4.6); bo = pulso(t, 5.4, 5.8, 6.4, 6.7); an = 4*a
        return {'mira': m, 'nariz': hu, 'ore': ((26*o1 + 4*math.sin(a), 10*o1), (26*o2 + 4*math.sin(a + 1), 10*o2)), 'cola': (.12*math.sin(2*a), .7*math.sin(3*a + .6)), '+aire': 1.3*math.sin(r), '+cad': (.022*math.sin(a), -.006 + .009*math.cos(r), 0), '+cadg': (0, 0, 2.2*math.sin(a)), '+pec': (-2.4*math.sin(r), 0, -2.0*math.sin(a)), '+cab': (1.6*math.cos(r - .4) + 9*hu - 16*bo, -17*pulso(t, 1.05, 1.5, 2.1, 2.4) + 16*pulso(t, 2.3, 2.7, 3.3, 3.6), 4*math.sin(a) + 6*bo),
                'boca': 4*max(0, math.sin(r)) + 40*bo, 'lengua': .8*bo, 'parp': (.9*bo, .9*bo), 'crin': .12*math.sin(r), 'comis': (.1 + .3*pulso(t, 6.8, 7.0, 7.6, 7.9),)*2, 'grun': .15 + .2*hu, 'olla': (.003*math.sin(r), 1.5*math.sin(r - .8), 0),
                'tcab': (6*math.sin(4*a), 30*math.sin(2*a), 8*math.sin(3*a)), 'tala': (.12 + .7*pulso(t, 6.0, 6.2, 6.5, 6.7),)*2, 'tboca': pulso(t, 6.0, 6.2, 6.5, 6.7), 'tparp': .9*pulso(t, 6.05, 6.2, 6.45, 6.6), 'pI': [(1.0, pie(-.255, .155, -14, -9*max(0, math.sin(an))*pulso(t, 4.6, 4.7, 5.3, 5.4)))]}
    return dict(K=[(0, dict(c='serio', comis=(.1, .1)))], extra=ex, vive=0, pest=(.7, 1.95, 4.27, 7.2))
@clip('Guardia_loop', 4)
def _(M):
    T = 4*B
    def ex(t, q): a = TAU*t/(2*B); b = TAU*t/T; return {'+cad': (.020*math.sin(b), -.012 + .016*math.cos(a), 0), '+tw': 4*math.sin(b), '+aire': 1.0*math.sin(a), '+pec': (-1.8*math.sin(a), 0, 0), '+cab': (2.6*math.cos(a - .4), 0, 2*math.sin(b)), 'mira': (4*math.sin(b), 0), 'cola': (.35 + .1*math.sin(b), .6*math.sin(a)), 'crin': .35 + .10*math.cos(a), 'boca': 7 + 5*math.sin(a), 'grun': .55, 'tcab': (6*math.cos(a), 0, 0), 'golpe': max(0, math.cos(a))**8, 'tala': (.12 + .45*max(0, math.cos(a + .9))**3, .12), 'mI': [(1.0, izq(-.565, .700 + .02*math.cos(a), .330 + .02*math.sin(a), (.05, -.72, .70), (.85, .10, .50), codo=(-.95, -.3, -.5)))]}
    return dict(K=[(0, dict(c='enojo'))], extra=ex, vive=0)
def _paso(t, T, f, L_, h, x, yaw, st=.6, tal=24, z0=0.0):
    """Un pie que apoya, empuja con la punta y vuela hacia adelante."""
    u = (t/T + f) % 1.0
    if u < st: v = u/st; return pie(x, z0 + L_*(.5 - v), yaw, -10*max(0, 1 - v/.16) + tal*max(0, (v - .62)/.38)**1.4)
    v = (u - st)/(1 - st); return pie(x, z0 - L_*.5 + L_*(v*v*(3 - 2*v)), yaw, tal*(1 - v)**1.3*1.1 - 10*max(0, (v - .7)/.3), h*math.sin(math.pi*v)**.8)
@clip('Camina_loop', 2, base=PARADA)
def _(M):
    T = 2*B; L_ = .62
    def ex(t, q):
        a = TAU*t/T; pi_ = max(0, math.cos(2*a - .55))**4
        return {'pD': [(1.0, _paso(t, T, 0, L_, .14, .235, 12, .60, 28))], 'pI': [(1.0, _paso(t, T, .5, L_, .14, -.235, -12, .60, 28))], '+tw': -12*math.cos(a - .25), '+cad': (.050*math.sin(a + .3), -.030*math.cos(2*a - .6), 0), '+cadg': (3, 0, 7*math.sin(a + .3)), '+pec': (2*math.cos(2*a), 0, -5*math.sin(a + .3)), '+cab': (5*math.cos(2*a - .9), 0, 4*math.sin(a)), 'cola': (.1 + .1*math.cos(2*a), .9*math.sin(a - .5)), 'crin': .10*math.cos(2*a), 'olla': (.010*pi_, 3*math.cos(2*a - 1.0), 0), 'golpe': max(0, math.cos(2*a))**8, 'tala': (.12 + .5*max(0, math.cos(2*a + .9))**3, .12), 'tcab': (7*math.cos(2*a), 0, 0), 'boca': 4 + 4*math.cos(2*a),
                'mI': [(1.0, izq(-.56, .74 + .03*math.sin(a), .14 + .22*math.cos(a), (-.05, -.8, .6), (1, 0, 0), codo=(-1, -.2, -.6)))]}
    return dict(K=[(0, dict(c='mando', cad=(0, -.085, 0), cadg=(9, 0, 0), comis=(0, 0)))], extra=ex, vive=0)
MORDIDA = lugar('Cabeza', (-.10, 1.372, .625), np.column_stack([-Y, X, Z]), 1.0)          # Herrumbre entre los dientes
@clip('Corre_loop', 1.4, base=PARADA)
def _(M):
    """En cuatro patas, con Herrumbre entre los dientes: así corren las hienas cuando va en serio."""
    T = 1.4*B
    def gal(u, z, l, x, st=.42):          # la mano: apoya, empuja hacia atrás y vuelve por el aire
        u %= 1.0
        if u < st: v = u/st; return V(x, .045, z + l*(.5 - v))
        v = (u - st)/(1 - st); return V(x, .045 + .30*math.sin(math.pi*v), z - l*.5 + l*(v*v*(3 - 2*v)))
    def ex(t, q):
        a = TAU*t/T; u = t/T; hD, hI = gal(u, .78, .74, .24), gal(u + .10, .84, .74, -.24); ab = lambda p: (.1, -.35 - 1.2*lim((p[1] - .05)/.2), 1); e = math.sin(a + .9)
        return {'mD': [(1.0, mano(tuple(hD + V(0, .055, 0)), 'raiz', ab(hD), (0, -1, -.3), 'plana', codo=(.6, .1, -1)))], 'mI': [(1.0, mano(tuple(hI + V(0, .055, 0)), 'raiz', ab(hI), (0, -1, -.3), 'plana', codo=(-.6, .1, -1)))],
                'pD': [(1.0, _paso(t, T, .52, .84, .22, .21, 8, .40, 40, .02))], 'pI': [(1.0, _paso(t, T, .42, .84, .22, -.21, -8, .40, 40, -.04))], 'raiz': (0, .05 + .055*math.sin(a - .7), 0), '+cadg': (9*math.sin(a + .3), 0, 0), '+cin': (12*e, 0, 0), '+pec': (9*math.sin(a + .1), 0, 0), '+cab': (5*math.sin(a - .8), 0, 2*math.sin(a)), 'cola': (.55 + .25*math.sin(a - .9), .3*math.sin(a)), 'ore': ((38 + 6*math.sin(a), 0), (38 + 6*math.sin(a + .5), 0)), 'crin': .35 + .15*math.sin(a), 'olla': (.014*max(0, math.sin(a)), 4*math.sin(a - .9), 0), 'ti': (.02*max(0, math.sin(a)), 0, 0, 0), 'tcab': (10*math.sin(a - .6), 0, 0)}
    return dict(K=[(0, dict(c='furia', cuch_=MORDIDA, cad=(0, -.170, -.14), cadg=(58, 0, 0), cin=(8, 0, 0), pec=(4, 0, 0), tw=0, cab=(4, 0, 0), boca=13, grun=1, tala=(.9, .9), tore=1, tceja=-1, tboca=.7))], extra=ex, vive=0)

# ============================================================================== su vida
DETRAS = dict(bal=piso_(-1.45, -.95, 14), col=piso_(1.05, -1.25, -8), esc=piso_(1.85, -.70, -20))
@clip('Te_vio', 16, (3, 4, 8, 11), base=PARADA)
def _(M):
    """Grita «¡HORDA!», apunta con la cuchilla y nadie se mueve. Nunca se mueven."""
    v, g, mi, tos = M; AP = empuña((.330, 1.330, .640), (-.05, .06, 1), (0, -1, 0), codo=(1, .1, -.1))
    K = une_k([(0, dict(c='serio', **DETRAS)), (.55, dict(nariz=1, cab=(8, 12, 0), grun=.4), 's', .2), (1.15, dict(nariz=0)), (v - .12, dict(ore=((0, 0), (0, 0)))), (v, dict(c='alerta', cab=(-8, 0, 0), ore=((-14, 6), (-14, 6)), crin=.5, tw=0, cad=(0, -.03, 0)), 'd', .12)],
              [(g - .22, dict(hi(0, 0), cadg=(-8, 0, 0), pec=(-10, 0, 0), cab=(-26, 0, 0), mD=empuña((.62, 1.50, -.05), (.25, .95, -.1), (0, 0, 1), codo=(1, .2, -.1)), mI=izq(-.66, 1.30, .05, (-.4, .8, .1), (.4, 0, .9), 'garra', codo=(-1, .1, -.2)), c='concentra'), 's', .24), (g, dict(cadg=(14, 0, 0), pec=(16, 0, 0), cad=(0, -.10, .06), cab=(-6, 0, 0), c='furia', boca=52, grun=1, crin=1, mD=AP, pD=pie(.265, .10, 20)), 'a', .12), (g + .95, dict(boca=0, grun=.4), 's', .2)], late((g,)), [(g + .1, dict(tala=(1, 1), tboca=1, tvu=1, ti=(.12, 0, 0, 0)), 'd', .1), (g + 1.0, dict(tvu=0, tboca=0, ti=(0, 0, 0, 0), tala=(.12, .12)), 's', .2)],
              # ... ¿horda?
              [(3.15, dict(c='alerta', crin=0, mira=(-12, 0))), (3.45, dict(mira=(12, 0))), (3.75, dict(mira=(0, 0), c='nervio')), (mi, dict(cab=(-4, 72, 0), mira=(16, 0), tw=18), 's', .28), (mi + .35, dict(tcab=(0, 150, 0)), 's', .2), (4.45, dict(cq=(0, 0, 0, 0, 24, 0)), 'R', .5), (4.62, dict(cab=(-2, 72, 8)))],
              # se aclara la garganta: bueno, voy yo
              [(5.0, dict(c='verguenza', cab=(10, 0, 0), mira=(0, -8), tw=4, pec=(17, 0, 0), cad=(0, -.10, 0), cadg=(8, 0, 0), mD=empuña((.56, .92, .30), (.28, .78, .56), (-.05, -.45, .9)), mI=izq(-.12, 1.28, .60, (.6, .7, -.1), (.2, 0, -1), 'puno', codo=(-1, -.5, .1)), tcab=(0, 0, 0)), 's', .30), (tos, dict(boca=10, pec=(22, 0, 0)), 'd', .06), (tos + .14, dict(boca=0, pec=(16, 0, 0))), (tos + .30, dict(boca=10, pec=(22, 0, 0)), 'd', .06), (tos + .44, dict(boca=0, pec=(16, 0, 0))), (6.25, dict(hi(0, 0), **POSE), 's', .3), (6.25, dict(mD=MD0, mI=MI0, c='enojo', mira=(0, 0), crin=.4, ore=((0, 0), (0, 0))), 's', .3), (6.9, dict())])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, v, (0, 2.15, .1), 1.5, .42, gy=0), palabra_('FxHorda', t, g, (0, 2.45, .2), 1.35, 1.0, gy=0, tiembla=.02), onda('enfurecida', t, g, 0, .1, 1.3), cegado(t, 4.35, 5.05, 'Cabeza', (0, 2.02, .1), gy=20)))
@clip('Pasa_lista', 24, (4, 8, 12, 17, 20), base=PARADA)
def _(M):
    """Balde, presente. Colador, presente. Escoba, presente. ¿Y el chiquitito del final?"""
    b_, c_, e_, ti_, sa = M; X_ = dict(bal=-1.62, col=-.54, esc=.54); ZS = .98; LI = lugar('ManoI', (0, -.05, .05), (-62, 180, 0), 1.15, eng='raiz'); ML = izq(-.26, 1.06, .44, (.3, .1, 1), (.4, 1, 0), 'agarra', codo=(-1, -.6, -.2))
    F_ = {n: piso_(x, ZS, 0) for n, x in X_.items()}          # formados mirando al frente, ella les pasa por detrás de la fila… y les habla al oído
    ZH = .02; anda = lambda t0, xa, xb, n=4, d=.24: [q for i in range(1, n + 1) for q in [(t0 + d*i, dict({('pD' if i % 2 else 'pI'): hi(xa + (xb - xa)*i/n, ZH, 0)['pD' if i % 2 else 'pI']}, raiz=(xa + (xb - xa)*i/n, 0, ZH), cad=(0, -.06 - .03*(i % 2), -.03)), 's', d*.95)]] + [(t0 + d*(n + 1), {('pI' if n % 2 else 'pD'): hi(xb, ZH, 0)['pI' if n % 2 else 'pD']}, 's', d*.95)]
    TOCA = lambda t, dx=.10, y=1.22: [(t - .16, dict(mD=der(dx + .16, y + .12, .62, (-.2, -.1, 1), (0, -1, 0), 'apunta', codo=(1, -.1, -.2)), cab=(16, -8, 0)), 's', .22), (t, dict(mD=der(dx, y, .78, (-.1, -.3, 1), (0, -1, 0), 'apunta', codo=(1, -.1, -.2)), boca=14), 'a', .12), (t + .3, dict(mD=der(dx + .20, y + .10, .58, (-.2, -.1, 1), (0, -1, 0), 'apunta', codo=(1, -.1, -.2)), boca=0), 's', .24)]
    K = une_k([(0, dict(c='mando', raiz=(X_['bal'], 0, ZH), pD=hi(X_['bal'], ZH)['pD'], pI=hi(X_['bal'], ZH)['pI'], cuch_=None, lista=LI, mI=ML, mD=CUELGA_D, tizon=lugar('piso', (1.52, 0, ZS), (0, 0, 0), 1.35), cab=(14, -10, 0), mira=(0, -8), thue=1, **F_)), (.02, dict(cuch_=lugar('Pecho', (.30, 1.02, -.42), (0, 0, 24)))), (.9, dict(cab=(4, 0, 0), mira=(0, 0)), 's', .3)],
              TOCA(b_, -.02), [(b_ + .02, dict(bq=(12, 0, 26, 0, 0, 0)), 'd', .08), (b_ + .35, dict(bq=(0,)*6), 'R', .5), (b_ + .45, dict(c='orgullo'))], anda(2.55, X_['bal'], X_['col']), TOCA(c_, -.02, 1.16), [(3.1, dict(c='mando')), (c_ + .02, dict(cq=(12, 0, 26, 0, 0, 0)), 'd', .08), (c_ + .50, dict(cq=(0, 0, 10, 0, -34, 0)), 'R', .5), (c_ + .50, dict(c='alerta', cab=(18, 0, 16))), (c_ + .78, dict(mD=der(.12, 1.20, .76, (-.6, 0, 1), (-1, 0, 0), 'plana', codo=(1, -.1, -.2))), 's', .16), (c_ + 1.0, dict(cq=(0,)*6, mD=der(.02, 1.20, .78, (-.6, 0, 1), (-1, 0, 0), 'plana', codo=(1, -.1, -.2)), c='tierno'), 's', .18)],
              anda(5.10, X_['col'], X_['esc'], 3, .2), [(5.2, dict(mD=CUELGA_D, c='mando', cab=(4, 0, 0)), 's', .2)], TOCA(e_, -.02), [(e_ + .02, dict(eq=(12, 0, 26, 0, 0, 0)), 'd', .08), (e_ + .35, dict(eq=(0,)*6), 'R', .5), (e_ + .45, dict(c='orgullo'))],
              # se va... y vuelve: alguien más está formado
              [(6.75, dict(mD=CUELGA_D, cab=(14, 0, 0), mira=(0, -10), c='concentra', lista=LI), 's', .24), (7.2, dict(mira=(10, -12), cab=(22, 40, 0), c='sorpresa'), 'd', .16)], anda(7.35, X_['esc'], 1.10, 2, .22), [(6.4, dict(tala=(0, 0), tceja=1)), (6.6, dict(ti=(.03, 0, 0, 0)), 's', .15), (ti_ - .1, dict(cad=(0, -.30, .02), cadg=(26, 0, 0), pec=(20, 0, 0), cab=(22, 30, 0), mira=(4, -12), c='mando', mD=der(.50, .62, .52, (-.1, -.4, 1), (0, -1, 0), 'apunta', codo=(1, -.1, -.4))), 's', .36), (ti_ + .15, dict(tcab=(-14, -10, 0), tfel=0), 's', .15), (ti_ + .55, dict(c='tierno'), 's', .1)],
              # el saludo más serio del mundo
              [(sa - .30, dict(cad=(0, -.02, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cab=(-4, 18, 0), mD=der(.30, 1.10, .30, (-.5, .3, .6), (-.6, 0, -.6), 'puno', codo=(1, -.3, -.2)), c='mando', mira=(0, -8)), 's', .3), (sa, dict(mD=der(.10, 1.17, .36, (-1, .1, .1), (-.1, 0, -1), 'puno', codo=(1, -.2, .1)), cab=(4, 18, 0)), 'a', .12), (sa + .12, dict(tala=(1, .2), ti=(.05, 0, 0, 0)), 'd', .1), (sa + .4, dict(ti=(0, 0, 0, 0)), 'a', .1), (sa + .5, dict(c='orgullo', comis=(.8, .8)))], [(sa + .95, dict(tfel=1, tboca=.5), 'p', .01), (sa + 1.15, dict(tcab=(0, 0, 0), ti=(.0, -90, 0, 0)), 'a', .3), (sa + 1.5, dict(c='sorpresa', cab=(26, 24, 0), mira=(4, -14)), 'd', .14)])
    return dict(K=K, fx=lambda t, C: une(*[golpe(i, t, q, (x + .02, y, ZS - .12), .55, gy=0) for i, (q, x, y) in enumerate(((b_, X_['bal'], 1.14), (c_, X_['col'], 1.10), (e_, X_['esc'], 1.14)))], corazones_(t, sa + .55, (1.52, .45, ZS), 1.2, 4, .22)))
@clip('Sopa', 24, (5, 7, 9, 16.5, 19), base=PARADA)
def _(M):
    """Una porción para cada soldado. Como nadie tiene hambre, sería una pena botarla."""
    p1, p2, p3, tr, eru = M; FO = dict(bal=piso_(-1.22, .42, 96), col=piso_(1.02, 1.12, -140), esc=piso_(1.50, -.10, -88)); OL = lugar('piso', (.20, .205, .62)); r0 = V(0, YS, -.10); PS = pies_sentada(-.10, 0, 1.55); PL = (('plato', (-.66, .035, .55)), ('plato2', (.52, .035, 1.02)), ('plato3', (.96, .035, .22)))
    W_ = lambda x, y, z: (x, y - r0[1], z - r0[2]); LAD = lambda x, y, z, **k: mano(W_(x, y, z), 'raiz', (-.7, -.1, .7), (0, -1, 0), 'agarra', codo=(1, .1, -.3), **k); CU = lugar('ManoD', (0, 0, 0), (0, 0, 0), 1.0, eng='raiz'); PLA = lambda x, y, z, l=-1: mano(W_(x, y, z), 'raiz', (.5*-l, 0, 1), (0, 1, 0), 'plana', codo=(l, .1, -.3)); EN = lambda l='I': lugar('Mano' + l, (0, .055, .06), (0, 0, 0), 1.0, eng='raiz')
    REM = lambda t0, t1: [(t0 + .17*i, dict(mD=LAD(.20 + .055*math.cos(i*1.57), .60, .60 + .055*math.sin(i*1.57))), 'l', .17) for i in range(int((t1 - t0)/.17))]
    K = une_k([(0, dict(SENTADA, **PS, raiz=tuple(r0), c='sereno', comis=(.6, .6), cuch_=CLAVADA(-1.45, -.70), olg=OL, cucharon=CU, mI=mano(W_(-.38, .32, .30), 'raiz', (.2, -.3, 1), (.2, -1, 0), 'suave', codo=(-1, .1, -.3)), mD=LAD(.15, .60, .58), cab=(20, 0, 0), mira=(0, -10), tala=(.1, .1), **FO))], REM(.1, 1.6),
              [(.9, dict(nariz=1, cab=(26, 0, 0), c='ilusion'), 's', .25), (1.55, dict(nariz=0, c='feliz', comis=(1, 1), cab=(12, 0, 6)), 's', .2)],
              *[une_k([(t - .72, dict(mD=LAD(.20, .52, .60)), 's', .14), (t - .70, {k: NADAP}), (t - .68, {k: EN('I')}), (t - .66, dict(mI=PLA(-.20, .46, .50)), 's', .2), (t - .46, dict(mD=LAD(-.13, .82, .46)), 's', .2), (t - .28, dict(mD=LAD(-.13, .76, .50)), 's', .14), (t - .06, dict(mI=PLA(p[0] if p[0] < .3 else .30, .11, p[2]), tw=14 if p[0] < -.2 else (-22 if p[0] > .2 else 0), cadg=(8, 0, 0), cab=(20, -28 if p[0] < -.2 else (28 if p[0] > .2 else 0), 0), mD=LAD(.14, .66, .56)), 's', .22), (t + (.0 if p[0] < 0 else .20), {k: lugar('piso', p)}, 's' if p[0] < 0 else 'd', .08 if p[0] < 0 else .24), (t + .06, dict(c='tierno', comis=(1, 1))), (t + .2, dict(mI=PLA(-.30, .34, .40), tw=0, cadg=(-6, 0, 0)), 's', .2)]) for t, (k, p) in zip((p1, p2, p3), PL)],
              # ¿y? ¿está rica?
              [(4.85, dict(mD=mano(W_(.36, .32, .30), 'raiz', (-.2, -.3, 1), (-.2, -1, 0), 'suave', codo=(1, .1, -.3)), mI=mano(W_(-.36, .32, .30), 'raiz', (.2, -.3, 1), (.2, -1, 0), 'suave', codo=(-1, .1, -.3)), cab=(2, 0, 0), c='ilusion', mira=(0, 0)), 's', .26), (4.70, dict(cucharon=lugar('OllaG', (.10, .16, .02), (0, 60, -26)))), (5.3, dict(cab=(4, -38, 0)), 's', .22), (5.9, dict(cab=(4, 36, 0)), 's', .26), (6.45, dict(cab=(4, 0, 0)), 's', .22), (6.6, dict(c='triste', cab=(14, 0, 0), ore=((24, 20), (24, 20))), 's', .2), (7.25, dict(c='astuto', mira=(-14, 0), ore=((0, 0), (0, 0)), cab=(4, 0, 0))), (7.5, dict(mira=(14, 0)))],
              # bueno, sería una pena botarla
              [(7.95, dict(mI=PLA(-.64, .10, .53), tw=14, cadg=(8, 0, 0), cab=(16, -26, 0), mira=(-8, -8)), 's', .22), (7.99, dict(plato=EN('I'))), (tr - .02, dict(mI=PLA(-.06, .95, .62), tw=0, cadg=(-10, 0, 0), cab=(-22, 0, 0), boca=30, c='feliz'), 's', .24), (tr + .05, dict(plato=lugar('ManoI', (.0, .055, .06), (-52, 0, 0), 1.0, eng='raiz')), 's', .1), (tr + .35, dict(boca=0, lengua=.8, cach=(1.25, 1.25))), (tr + .42, dict(plato=EN('I'), mI=PLA(-.66, .12, .52), cab=(6, 20, 0), tw=0, cadg=(-4, 0, 0)), 's', .16), (tr + .48, dict(plato=lugar('piso', (-.66, .035, .55)))), (tr + .5, dict(mD=PLA(.90, .10, .26, 1)), 's', .16), (tr + .52, dict(plato3=EN('D'))), (tr + .76, dict(mD=PLA(.06, .95, .62, 1), cab=(-22, 0, 0), boca=30, lengua=0), 's', .18), (tr + .80, dict(plato3=lugar('ManoD', (.0, .055, .06), (-52, 0, 0), 1.0, eng='raiz')), 's', .06), (tr + 1.06, dict(boca=0, cach=(1.35, 1.35), plato3=EN('D')), 's', .1), (tr + 1.26, dict(mD=dict(PLA(.90, .12, .26, 1), arco=(.10, .05, .05))), 's', .34), (tr + 1.28, dict(plato3=lugar('piso', (.96, .035, .22)))), (tr + .9, dict(cab=(0, 0, 0), c='sereno'))],
              [(eru - .2, dict(cadg=(-12, 0, 0), pec=(6, 0, 0), cab=(-10, 0, 0), mI=mano((-.10, .84, .42), 'raiz', (.8, .2, 0), (0, 0, -1), 'plana', codo=(-1, -.3, -.2)), mD=mano(W_(.36, .32, .30), 'raiz', (-.2, -.3, 1), (-.2, -1, 0), 'suave', codo=(1, .1, -.3)), c='sorpresa', cach=(1.4, 1.4)), 's', .2), (eru, dict(boca=48, lengua=.8, cach=(1, 1), pec=(20, 0, 0), cab=(-4, 0, 0), c='loca'), 'a', .10), (eru + .55, dict(boca=0, lengua=0, c='verguenza', cab=(14, -12, 0), mira=(-10, 0)), 's', .2)], [(eru + .05, dict(tvu=1, ti=(.16, 0, 0, 0), tceja=-1, tala=(1, 1)), 'd', .1), (eru + .9, dict(tvu=0, ti=(0, 0, 0, 0), tceja=.4, tala=(.12, .12)), 's', .2)],
              [(10.75, dict(mI=mano(W_(-.86, 1.04, .36), 'raiz', (-.6, .1, .8), (0, -1, 0), 'plana', codo=(-1, -.2, -.3)), tw=18, cab=(2, -34, 0), c='tierno', comis=(1, 1)), 's', .3), *[(10.95 + .3*i, dict(mI=mano(W_(-.90, 1.04 - .06*(i % 2 == 0), .38), 'raiz', (-.6, .1, .8), (0, -1, 0), 'plana', codo=(-1, -.2, -.3)), bq=(5 if i % 2 == 0 else 0, 0, 12 if i % 2 == 0 else 0, 0, 0, 0)), 's', .15) for i in range(3)], (11.9, dict())])
    return dict(K=K, fx=lambda t, C: une(humito(t, .1, 11.6, 'mundo', (.22, .40, .66), .8), palabra_('FxBurp', t, eru, (0, 1.75, .3), 1.3, .8, gy=0, tiembla=.02), palabra_('FxNam', t, tr + .15, (.05, 1.62, .3), .9, .9, gy=0), corazones_(t, 2.6, (-1.1, 1.25, .45), 1.2, 3, .3)))

# ------------------------------------------------------------------------------ armar
def recluta():
    import recluta as Q; return Q.montar(Q.construir())
def clips(solo=None):
    import carronera_clips2          # suma los suyos a CLIPS
    out = []
    for n, (T, f, b) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); ex = d.get('extra'); p = actuar(L, d['K'], ex, d.get('fx'), d.get('base', b), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0)); out.append(Clip(n, T, p))
    return out
def todos(solo=None): import carronera_ataques as A; return clips(solo) + A.clips(solo)
def animar(m, solo=None): mr = recluta(); hornear(m, mr, todos(solo)); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from carronera_ataques import IMP; import carronera_ataques2, carronera_clips2; return dict(MARCAS, **IMP)
