"""Clips del Sapo ninja: esperas con personalidad, maneras de moverse y reacciones. Los ataques están en shinobi_ataques.py.

La historia: se cree el ninja más silencioso del pantano, pero croa cuando se pone nervioso. Lo vigila el Maestro Grillo, cien años, que medita en su
cabeza; el sapo se muere de ganas de comérselo y se aguanta por respeto (y por los bastonazos).
"""
import math
import numpy as np
from prismas import *
from shinobi_poses import *
from shinobi_fx import *
import shinobi
from shinobi import LOMO
from shinobi import cara_

# ------------------------------------------------------------------------------ manos y objetos de siempre (en medidas del reposo)
def disco(n=(0, 0, 1), a=0.0): return lleva(Z, n) @ rz(math.radians(a))
def ref(l, q): return q if l == 'D' else espejo(q)
def en_anillo(cara=1, d=(-1, 0, 0), **k): return mano(tuple(LOMO + Z*.028*cara), 'Estrella', d, (0, 0, -cara), 'agarra', **k)          # la mano agarra el aro de la estrella por esa cara
SELLO_I = GUARDIA['mI']; GARRA_D = GUARDIA['mD']
def junta_manos(p=(0, .500, .270), d=(0, 1, .10), pose='sello', en='pecho', a=.016): return dict(mD=mano((p[0] + a, p[1], p[2]), en, d, (-1, 0, 0), pose, codo=(.9, -.6, .1)), mI=mano((p[0] - a, p[1], p[2]), en, d, (1, 0, 0), pose, codo=(-.9, -.6, .1)))
def silencio(l='I'): return ref(l, mano((.012, .600, .372), 'cabeza', (-.12, 1, .10), (-.25, 0, -1), 'apunta', codo=(.8, -.8, .2)))
def tapaboca(l, y=.610): return ref(l, mano((.070, y, .358), 'cabeza', (-.85, .42, .10), (-.18, 0, -1), 'plana', codo=(1, -.5, .1)))
def mejilla(l): return ref(l, mano((.245, .640, .262), 'cabeza', (.10, 1, .05), (-.75, 0, -.65), 'plana', codo=(1, -.4, .1)))
def rodilla(l): return ref(l, mano((.205, .275, .165), 'raiz', (.25, -.35, 1), (0, -1, -.3), 'suave', codo=(1, .1, -.4)))
def cadera_(l): return ref(l, mano((.215, .372, .020), 'pecho', (-.55, -.45, .55), (-.9, 0, -.3), 'suave', codo=(1, 0, -.75)))
def colgando(l): return ref(l, mano((.245, .235, .050), 'pecho', (.10, -1, .15), (-1, 0, 0), 'suave', codo=(.6, -.2, -.9)))
def jala_mascara(y=.600): return mano((-.030, y, .345), 'cabeza', (.55, .55, .10), (0, 0, -1), 'pinza', codo=(-.9, -.7, .1))
def arma(l, p, hoja, palma, en='raiz', inv=True, **k):
    """Puño que lleva un kunai: «hoja» es hacia dónde apunta el filo y «palma» hacia dónde mira la palma."""
    T = -np.asarray(hoja, float) if inv else np.asarray(hoja, float); return mano(p, en, tuple(np.cross(T, palma)*(1 if l == 'D' else -1)), palma, 'agarra', **k)
def kunai_en(m, l, inv=True): h = m.mano[l]; b = h['t']*(-1 if inv else 1); z = uni(h['p'] - b*np.dot(h['p'], b)); return lugar('mano' + l, tuple(b*.070 + h['p']*.016), np.column_stack([np.cross(b, z), b, z]), 1.45)          # en la mano crecen: si no, de lejos no se ven
def funda(): return mano((.205, .330, -.010), 'raiz', (.20, -.75, -.60), (-1, 0, -.1), 'agarra', codo=(.9, .2, -.9))
def lomo(): return mano((.235, .560, -.150), 'pecho', (-.35, .55, -.75), (-.6, -.1, -.6), 'agarra', codo=(1, .4, -.1))
def paso(l, x=0.0, z=0.0, yaw=0.0, arco=.07, **k): return {'p' + l: pie(x, k.pop('y', 0.0), z, yaw, en='mundo', arco=arco, **k)}
def pies(xD, zD, xI, zI, yD=8, yI=-8, TD=None, **k): return {**paso('D', xD, zD, yD, **k), **paso('I', xI, zI, yI, **k)}
PARADO = pies(.035, -.075, -.030, .085, 12, -4)
def dardo(t, *K):
    """Miradas que saltan de un punto a otro, como los ojos de verdad."""
    v = K[0][1]
    for a, b in zip(K, K[1:]):
        if t >= b[0]: v = b[1]; continue
        u = lim((t - b[0] + .07)/.07); return np.asarray(a[1], float)*(1 - u) + np.asarray(b[1], float)*u if u > 0 else np.asarray(a[1], float)
    return np.asarray(v, float)


# ------------------------------------------------------------------------------ esperas
def quieto(m):
    T = 4.0
    def ex(t, q):
        a = TAU*t/2; w = TAU*t/T; s = math.sin(a); mi = dardo(t, (0, (0, 0)), (.95, (24, 2)), (1.75, (-22, 0)), (2.35, (-20, 10)), (2.90, (0, 0)), (9, (0, 0))); dd = dedos('sello').copy(); dd[1:3, 0] += 5*math.sin(a*2); dg = dedos('garra') + np.array([[0, 10*math.sin(a*1 + i*.9)] for i in range(4)])
        nod = max(0, math.sin(TAU*(t/T - .12)))**2; sal = campana(t, 3.05, .16)
        return dict(aire=.5 + .5*s, mira=mi, parp=parpadeo(t, (.92, 2.87, 3.10)), **{'+cad': (.012*math.sin(w), -.007*s - .004, 0), '+cadg': (0, 2*math.sin(w), 1.6*math.sin(w)), '+pec': (1.6*math.sin(a - .4), 2.5*math.sin(w - .3), -1.6*math.sin(w - .2)), '+cab': (-1.2*math.sin(a - .8), float(mi[0])*.22 + 1.5*math.sin(w), 1.6*math.sin(w - .6)), '+ceja': (0, 2*math.sin(w*2))},
                    gri=(.0015*s, 9*nod - 12*sal, 0, 4*math.sin(w)), gcab=(24*nod - 20*sal, 0, 5*math.sin(w)), gD=(3*s, 0, 0), gI=(4*s, 0, 0), buche=1 + .16*max(0, math.sin(a*1 + 1.2)),
                    mI=[(1.0, mano((-.075, .515 + .004*s, .255), 'pecho', (.10, 1, .12), (1, 0, .12), dd, codo=(-.8, -.7, .1)))], mD=[(1.0, mano((.265, .300 + .006*s, .030), 'pecho', None, None, dg, codo=(.8, -.1, -.8), gl=(4*s, 0, 0)))], viento=.10 + .08*math.sin(w))
    return T, actuar([(0, {})], ex, vive=0)

def tentacion(m):
    """Mira al grillo, se le cae la baba, saca la lengua... ¡TOC!"""
    T = 5.8; HIT = 3.36; rico = ((-30, 36), (30, 36))
    K = [(0, {}), (.35, dict(mira=(8, 20), c='normal')), (.62, dict(mira=rico, c='antojo', cab=(-16, 0, 0), pec=(-3, 0, 0))), (.95, dict(mI=jala_mascara(), pec=(2, 0, 0))), (1.18, dict(mI=jala_mascara(.520), masc=0, comis=.6), 's', .16), (1.22, dict(masc=0), 'p', .02), (1.30, dict(boca=9, comis=1.0)), (1.55, dict(lengua=.9, mI=mano((-.055, .470, .260), 'pecho', (.5, .7, .4), (.6, -.3, -.5), 'garra'), mD=mano((.055, .470, .265), 'pecho', (-.5, .7, .4), (-.6, -.3, -.5), 'garra'))),
         (2.05, dict(lengua=.2, boca=20, cab=(-20, 0, 0), cad=(0, -.03, 0))), (2.60, dict(up=54, lo=50)), (HIT - .30, dict(cabp=(0, .004, 0))), (HIT + .05, dict(aplasta=.88, cab=(12, 0, 0), cad=(0, -.075, 0), c='dolor', boca=30, comis=-1, mira=(0, 0)), 'D', .06), (HIT + .22, dict(aplasta=1.05), 'f', .15), (HIT + .40, dict(aplasta=1.0), 'f', .16),
         (HIT + .55, dict(c='llora', boca=12, cab=(6, 0, -7), mD=mano((.060, .820, .300), 'cabeza', (-.4, .8, -.45), (0, -.55, -.8), 'plana', codo=(1, -.3, .2)), mI=colgando('I')), 's', .28), (HIT + 1.20, dict(c='astuto', cab=(-6, 26, 4), pec=(0, 16, 0), mira=(30, 12), comis=(0, .3), boca=4, mD=cadera_('D'), mI=cadera_('I'), cad=(0, -.018, 0)), 's', .34), (HIT + 1.75, dict(mI=jala_mascara(.530), cab=(-4, 12, 0)), 's', .22), (HIT + 1.95, dict(mI=jala_mascara(.615), masc=0), 's', .16), (HIT + 1.97, dict(masc=1, comis=0, boca=0), 'p', .02), (T, dict(GUARDIA_), 's', .36)]
    gd = [(2.35, dict(gojo=0)), (2.44, dict(gojo=1, gcab=(-4, 0, 0)), 'd', .08), (2.85, dict(gcab=(8, 0, 0))), (HIT - .06, dict(gD=(-105, 0, -20), gri=(.012, -12, 0, 0)), 'd', .28), (HIT, dict(gD=(38, 0, 8), gri=(.004, 24, 0, 0)), 'A', .06), (HIT + .30, dict(gD=(30, 0, 0))), (HIT + .70, dict(gD=(0, 0, 0), gri=(0, 0, 0, 0), gcab=(-10, 0, 0))), (HIT + 1.3, dict(gcab=(0, 24, 0))), (HIT + 1.7, dict(gcab=(0, 0, 0), gojo=0))]
    def fx(t, c):
        o = {}
        if .55 < t < HIT: o['FxBaba'] = dict(s=1.2*pulso(t, 1.2, 1.7, HIT - .4, HIT - .2)*(1 + .12*math.sin(t*9)), d=(0, -.03*sube(t, 1.6, 3), 0))
        if 1.95 < t < HIT + .10:
            g = c.pos['Cojin'] + c.W['Cojin'] @ V(0, .07, .075); a = c.espacio('Mandibula')[1]((0, .668, .18)); u = k1(t, (1.95, 0), (2.4, .45, 'd'), (3.05, .86), (HIT - .03, .93, 'l'), (HIT + .09, 0, 'a')); P = a + (g - a)*u + V(.05*math.sin(t*4.3)*(1 - u), .02*math.sin(t*7), .30*math.sin(math.pi*min(1, u*1.05))*1.0)
            if u > .02: o.update(lengua_(c, P, comba=(0, .03, .24*u), gordo=.045))
        p = c.pos['Cojin'] + c.W['Cojin'] @ V(0, .03, .09); return une(o, chispa(0, t, HIT, p, 1.9, .20), chispa(1, t, HIT + .03, p + V(.12, .05, 0), 1.0, .22), chispa(2, t, HIT + .05, p + V(-.13, .03, 0), .9, .22), dice('FxToc', t, HIT, HIT + .62, p + V(.17, .20, .02), 1.5, g=-6, tiembla=.004), lagrimas(t, HIT + .45, HIT + 1.05, .9), notas(t, HIT + 1.22, HIT + 1.85, (-.18, .72, .36)))
    return T, actuar(K + gd, None, fx, pestañea=(.30, 1.5, 2.1, HIT + 1.1, 5.5))

def croac(m):
    """Chsss... el ninja más silencioso del mundo. ¡CROAC!"""
    T = 4.6; H = 2.20; bajo = dict(cad=(0, -.115, .02), cadg=(16, 0, 0), pec=(16, 0, 0), cab=(-26, 0, 0))
    K = [(0, {}), (.42, dict(bajo, c='astuto', mI=silencio('I'), mD=mano((.30, .330, .10), 'pecho', (.3, .2, 1), (0, -1, 0), 'abierta'), pD=pie(.06, 0, -.02, 14, 12), pI=pie(-.05, 0, .12, -8, 0)), 's', .42), (.80, dict(mira=(30, 0), cab=(-24, 26, 0)), 's', .25), (1.22, dict(mira=(-30, 0), cab=(-24, -26, 0)), 's', .28), (1.50, dict(mira=(0, 0), cab=(-24, 0, 0), buche=1.35, c='alerta'), 's', .20), (1.72, dict(buche=2.1, c='sorpresa', cach=1.12)), (1.92, dict(mI=mano((-.050, .560, .270), 'pecho', (.5, .8, .1), (.2, 0, -1), 'garra'), mira=(0, -26))), (H - .06, dict(buche=3.0, cach=1.35, c='susto', cab=(-14, 0, 0), aplasta=.95)),
         (H, dict(masc=0), 'p', .01), (H, dict(boca=30, buche=1.0, cab=(-34, 0, 0), aplasta=1.10, mI=mano((-.36, .52, .18), 'pecho', (-.6, .8, .2), (0, 0, 1), 'abierta'), mD=mano((.36, .52, .18), 'pecho', (.6, .8, .2), (0, 0, 1), 'abierta')), 'D', .08), (H + .10, dict(raiz=(0, .16, 0), pD=pie(.05, -.03, .02, 20, 50), pI=pie(-.05, -.03, .02, -20, 50), aplasta=1.05), 'd', .10), (H + .28, dict(raiz=(0, 0, 0), aplasta=1), 'a', .16), (H + .36, dict(aplasta=.90, pD=pie(.05, 0, -.03, 14), pI=pie(-.05, 0, .05, -10)), 'f', .08), (H + .52, dict(aplasta=1, boca=2, cach=.9, mD=tapaboca('D'), mI=tapaboca('I', .588), cab=(-8, 0, 0), cad=(0, -.09, 0)), 's', .22),
         (H + .90, dict(mira=(32, 4), cab=(-8, 24, 0)), 's', .10), (H + 1.35, dict(mira=(-32, 4), cab=(-8, -24, 0)), 's', .12), (H + 1.75, dict(mira=(0, 6), cab=(2, 0, 6), c='triste')), (H + 1.95, dict(masc=1), 'p', .01), (T, dict(GUARDIA_), 's', .42)]
    G = [(H + .02, dict(gri=(.045, -20, 0, 0), gojo=1, gcab=(-20, 0, 0)), 'd', .05), (H + .30, dict(gri=(0, 0, 0, 0)), 'a', .2), (H + .62, dict(gcab=(26, 0, 0), gI=(-95, 0, 20))), (H + .85, dict(gcab=(26, 18, 0)), 'f', .2), (H + 1.05, dict(gcab=(26, -18, 0)), 'f', .2), (H + 1.25, dict(gcab=(26, 18, 0)), 'f', .2), (H + 1.45, dict(gcab=(26, -14, 0)), 'f', .2), (H + 1.9, dict(gcab=(0, 0, 0), gI=(0, 0, 0), gojo=0))]
    fx = lambda t, c: une(sudor(t, 1.55, H + .1), sudor(t, H + .6, H + 1.6, 'I'), rubor(t, H + .35, T - .25), dice('FxCroac', t, H, H + .75, (0, 1.20, .16), .80, tiembla=.005), aro(0, t, H, c.espacio('cabeza')[1]((0, .62, .36)), (.12, .42), .30), aro(2, t, H + .10, c.espacio('cabeza')[1]((0, .62, .40)), (.12, .52), .34), polvo(t, H + .28, (0, 0, 0), .28))
    return T, actuar(K + G, None, fx, pestañea=(.6, 1.05, H + .75, H + 1.15, H + 1.62))

LOTO = dict(pD=pie(-.235, .150, .175, -72, 0, 28, rod=2.2), pI=pie(.215, .118, .205, 72, 0, -28, rod=2.2))
def medita(m):
    """Flota en paz total... hasta que pasa una mosca."""
    T = 7.0; B = 4.62; ok = lambda l: ref(l, mano((.262, .338, .165), 'raiz', (.45, .10, 1), (0, 1, -.1), 'ok', codo=(1, -.5, -.2)))
    K = [(0, {}), (.30, dict(cad=(0, -.07, 0), aplasta=.95, **junta_manos()), 's', .3), (.62, dict(raiz=(0, .20, 0), aplasta=1.03, cad=(0, 0, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(0, 0, 0), cab=(0, 0, 0), c='sereno', **LOTO), 'd', .32), (1.0, dict(raiz=(0, .15, 0), aplasta=1, mD=ok('D'), mI=ok('I')), 's', .38), (1.05, dict(estrella=lugar('raiz', (0, .90, -.27), disco()), furia=.0), 's', .75),
         (2.55, dict(up=(-10, 34), lo=(14, 40), ceja=((2, -4), (10, -8)), mira=(0, 0)), 'f', .12), (3.60, dict(up=(-10, 44), ceja=((-8, 14), (8, 4)))), (3.75, dict(c='enojo', mira=((-26, -20), (26, -20)), cab=(0, 0, 0)), 'f', .12), (4.20, dict(c='antojo', mira=((-26, -20), (26, -20)))), (B - .10, dict(c='concentra', mira=(0, 0), cab=(-14, 0, 0), masc=1)), (B - .06, dict(masc=0), 'p', .02), (B, dict(boca=30, cab=(10, 0, 0)), 'A', .07), (B + .16, dict(boca=4, cach=1.30, c='feliz', comis=.8, cab=(-4, 0, 0)), 'f', .08), (B + .50, dict(c='sorpresa', mira=(0, -20))),
         (B + .52, dict(raiz=(0, .15, 0)), 's', .1), (B + .74, dict(raiz=(0, -.135, 0), pD=pie(.05, .0, .24, 22, -24, en='mundo', rod=1.4), pI=pie(-.05, .0, .24, -22, -24, en='mundo', rod=1.4), cadg=(-14, 0, 0), mD=mano((.33, .20, -.02), 'raiz', (.5, -.6, .2), (-.3, -1, 0), 'abierta'), mI=mano((-.33, .20, -.02), 'raiz', (-.5, -.6, .2), (.3, -1, 0), 'abierta')), 'A', .18), (B + .80, dict(aplasta=.84, c='equis'), 'D', .06), (B + .95, dict(aplasta=1.05)), (B + 1.1, dict(aplasta=1)), (B + 1.25, dict(c='triste', cach=1.1, cab=(-8, 0, 8), mira=(0, 30))), (B + 1.62, dict(cach=.8, buche=1.7, c='astuto'), 'f', .15), (B + 1.78, dict(buche=1.0, masc=0), 'f', .15), (B + 1.80, dict(masc=1), 'p', .02), (B + .70, dict(estrella=None), 'A', .22), (T, dict(GUARDIA_, raiz=(0, 0, 0)), 's', .52)]
    def ruta(t):
        a = t*7.5; q = V(.55*math.cos(a*.53)*k1(t, (2.0, 1.6), (3.3, .6)), .80 + .10*math.sin(a*1.1) + .10*math.sin(a*.37), .42 + .16*math.sin(a*.71)); return q
    def ex(t, q):
        fl = pulso(t, .9, 1.4, B + .45, B + .5); o = {'+raiz': (0, .022*math.sin(t*2.6)*fl, 0), '+gri': (.028*fl + .006*math.sin(t*3.1)*fl, 0, 0, 0), 'giro_e': 150*max(0, t - .9)*1.0 if t < B + .70 else 0, '+cadg': (0, 3*math.sin(t*1.7)*fl, 0)}
        if 2.55 < t < 3.62: r = c_ojo(ruta(t)); o['mira'] = ((0, 0), r)
        return o
    c_ojo = lambda p: (math.degrees(math.atan2(p[0] + .17, max(.12, p[2] - .11))), math.degrees(math.atan2(p[1] - .99, .45)))
    def fx(t, c):
        o = {}; nz = c.espacio('cabeza')[1]((0, .735, .345))
        if 1.9 < t < B + .06:
            u = sube(t, 3.38, 3.68); p = ruta(t)*(1 - u) + nz*u
            if t > B - .10: p = p + V(.10, .22, .30)*sube(t, B - .10, B)
            o.update(mosca(t if u < .98 or t > B - .1 else 0, p, (0, math.degrees(math.sin(t*4))*(1 - u) + 180*u, 0), 1.7*sube(t, 1.9, 2.0)))
            if t > B - .02: k = 1 - sube(t, B + .02, B + .06); o['FxMosca']['s'] = 1.7*max(.002, k)
        if B - .02 < t < B + .16: u = k1(t, (B - .02, 0), (B + .02, 1, 'd'), (B + .05, 1), (B + .15, 0, 'a')); a = c.espacio('Mandibula')[1]((0, .668, .18)); o.update(lengua_(c, a + (nz + V(.10, .22, .30) - a)*u, gordo=.05))
        if fl_(t): o['FxOnda0'] = dict(p=(0, .01, 0), s=(.34 + .05*math.sin(t*2.6), 1, .34 + .05*math.sin(t*2.6)))
        return une(o, polvo(t, B + .74, (0, 0, .05), .42), chispa(0, t, B + .76, (.28, .95, .1), 1.1), chispa(1, t, B + .76, (-.28, .9, .1), 1.0), vapor(t, 3.55, 4.2), sudor(t, B + .5, B + 1.0))
    fl_ = lambda t: 1.0 < t < B + .5
    return T, actuar(K, ex, fx, pestañea=(B + 1.5,))

def se_luce(m):
    """Tira la estrella al aire, posa con los ojos cerrados... y no cae donde creía."""
    T = 6.0; A = .95; CL = 2.55; sue = V(.205, .330, .470); cae = lugar('mundo', tuple(sue), disco((1, .10, .18), 20)); alto = lugar('mundo', (.30, 2.35, .30), disco((.3, 1, .2)))
    K = [(0, {}), (.30, dict(mD=lomo(), pec=(2, -14, 0), c='astuto'), 's', .28), (.62, dict(estrella=lugar('raiz', (.46, .46, .10), disco((1, 0, 0))), mD=en_anillo(-1), pec=(4, -22, 0), cad=(0, -.05, 0)), 's', .30), (.82, dict(cad=(0, -.09, 0), pec=(10, -30, 0), estrella=lugar('raiz', (.45, .38, .02), disco((1, .1, 0)))), 's', .2), (A, dict(estrella=lugar('mundo', (.44, .92, .22), disco((.7, .7, .1))), mD=mano((.40, .800, .20), 'raiz', (.2, 1, .1), (-.2, 0, 1), 'abierta'), cad=(0, .02, 0), pec=(-12, 6, 0), cab=(-26, 6, 0), mira=(6, 34)), 'a', .13), (1.55, dict(estrella=alto), 'd', .60),
         (1.40, dict(c='sereno', cab=(-8, -18, -6), mira=(0, 0), pec=(-6, -24, 0), mD=mano((-.050, .485, .190), 'pecho', (-1, .12, -.25), (.2, 0, -1), 'plana', codo=(.8, -.7, .3)), mI=mano((.070, .440, .240), 'pecho', (1, .15, -.25), (-.2, 0, -1), 'plana', codo=(-.8, -.7, .3)), cadg=(0, -20, 0), pD=pie(.02, 0, -.06, 24), pI=pie(-.04, 0, .06, -30, 0)), 's', .34), (2.05, dict(mD=mano((.360, .560, .170), 'pecho', (.7, .30, .6), (0, 1, .1), 'abierta', codo=(.8, -.7, 0)), up=(-6, -6), comis=0), 's', .28), (CL, dict(estrella=cae), 'a', .85), (CL + .03, dict(c='susto', aplasta=1.06, cab=(-14, 0, 0), raiz=(0, .05, -.03), pD=pie(.03, 0, -.10, 24), mira=(26, -20)), 'D', .06), (CL + .22, dict(raiz=(0, 0, -.04), aplasta=1), 'a', .15),
         (CL + .75, dict(cab=(14, 22, 0), pec=(8, 10, 0), mira=(24, -26), c='miedo'), 's', .35), (CL + 1.15, dict(mD=en_anillo(-1, (0, 1, 0)), mI=en_anillo(1, (0, 1, 0)), cad=(.05, -.08, .06), pec=(16, 22, 0), c='concentra', pD=pie(.06, 0, -.10, 24), pI=pie(-.02, 0, .10, -10)), 's', .32), (CL + 1.45, dict(cad=(-.03, -.10, -.10), pec=(-6, 14, 0), cab=(-20, 10, 0), c='dolor', cach=1.2), 's', .2), (CL + 1.60, dict(cad=(.03, -.08, .02)), 's', .14), (CL + 1.88, dict(cad=(-.05, -.12, -.14), pec=(-14, 10, 0)), 's', .24)]
    J = CL + 1.95; K += [(J + .10, dict(estrella=lugar('raiz', (.30, .72, .28), disco((.9, .3, .3), 60)), raiz=(0, .02, -.12), cadg=(-10, 0, 0), pec=(-10, 0, 0), cab=(-16, 0, 0), c='sorpresa'), 'd', .10), (J + .30, dict(raiz=(0, 0, -.16), mD=en_anillo(-1), mI=mano((-.36, .52, .10), 'pecho', (-.7, .6, .2), (0, 0, 1), 'abierta')), 's', .2), (J + .70, dict(estrella=lugar('raiz', (.46, .46, .10), disco((1, 0, 0), 90)), raiz=(0, 0, -.08), pec=(4, -10, 0), cab=(-6, 0, 0), cach=.8, c='astuto', mira=(-24, 4), cad=(0, -.02, 0)), 's', .34), (J + .95, dict(mD=lomo(), estrella=lugar('Pecho', tuple(LOMO), disco(a=90))), 's', .26), (T, dict(GUARDIA_, raiz=(0, 0, 0), estrella=lugar('Pecho', tuple(LOMO), disco(a=90))), 's', .30)]
    gi = lambda t: k1(t, (.62, 0), (A, -60, 'a'), (CL - .02, -1440, 'l'), (CL, -1440))
    def ex(t, q): v = campana(t, CL + .10, .16)*math.sin(t*70); return {'giro_e': gi(t) if t < CL else -1440 + 5*math.sin((t - CL)*46)*math.exp(-(t - CL)*6), '+gcab': (0, 0, 0)}
    G = [(CL + .02, dict(gojo=1, gri=(.02, -14, 0, 0)), 'd', .05), (CL + .3, dict(gri=(0, 0, 0, 0))), (CL + .8, dict(gcab=(18, 18, 0), gI=(-60, 0, 0))), (CL + 1.7, dict(gcab=(0, -10, 0), gI=(0, 0, 0))), (J + .5, dict(gojo=0, gcab=(0, 0, 0)))]
    fx = lambda t, c: une(dict(FxBrillo0=dict(p=(.20, 1.02, .30), s=1.5*campana(t, 1.72, .22), g=(0, 0, t*160))), dict(FxBrillo1=dict(p=(-.24, .74, .34), s=1.0*campana(t, 1.92, .18), g=(0, 0, t*160))), polvo(t, CL, (sue[0], 0, sue[2]), .22, s=.55), chispa(0, t, CL, (sue[0], .04, sue[2] + .05), 1.3), sudor(t, CL + .30, CL + 1.2), sudor(t, CL + .36, CL + 1.25, 'I'), polvo(t, J, (sue[0], 0, sue[2]), .18, s=.5), rubor(t, J + .4, T - .2))
    return T, actuar(K + G, ex, fx, pestañea=(.45, CL + .55, J + .62))

def almuerzo(m):
    """Onigiri de mosca: huele, muerde, convida... y el maestro prefiere meditar."""
    T = 5.6; boc = lambda y=.590, z=.375: lugar('cabeza', (.030, y + .012, z + .012), giro(10, -47, 0), 1.6); con_ = lambda y=.590, z=.375: mano((.075, y - .030, z + .010), 'cabeza', (-.75, .62, .15), (-.35, .30, -1), 'pinza', codo=(1, -.8, .2)); M1 = 1.72
    K = [(0, {}), (.32, dict(mD=mano((.165, .285, .150), 'cadera', (-.35, -.65, .4), (-.3, 0, -1), 'pinza', codo=(1, .1, -.3)), cab=(16, 12, 0), mira=(10, -28), c='normal'), 's', .30), (.62, dict(mI=jala_mascara()), 's', .24), (.80, dict(mI=jala_mascara(.520)), 's', .16), (.82, dict(masc=0, comis=.7), 'p', .02), (.75, dict(oni=boc(.560, .50), mD=con_(.560, .50), cab=(-2, 0, 0), mira=(0, -12), c='antojo', pec=(2, 0, 0)), 's', .40), (1.02, dict(mI=cadera_('I'))), (1.35, dict(c='feliz', cab=(-12, 0, 5), comis=1), 'f', .2), (M1 - .12, dict(oni=boc(.600, .47), mD=con_(.600, .47), boca=34, c='antojo', cab=(-18, 0, 0), comis=.3), 'f', .22), (M1, dict(oni=boc(.602, .375), mD=con_(.602, .375), boca=6, cab=(6, 0, 0), cach=1.35), 'A', .11), (M1 + .01, dict(onim=1), 'p', .01), (M1 + .25, dict(oni=boc(.500, .46), mD=con_(.500, .46), c='feliz', comis=1, cab=(-4, 0, 0)), 's', .22),
         (3.05, dict(c='normal', mira=((-28, 34), (28, 34)), cab=(-12, 0, 0))), (3.40, dict(oni=lugar('cabeza', (.105, .955, .275), giro(10, -47, 0), 1.35), mD=mano((.145, .895, .275), 'cabeza', (-.5, .8, -.2), (-.35, .2, -1), 'pinza', codo=(1, -.6, .1)), comis=.6)), (4.00, dict(oni=boc(.600, .47), mD=con_(.600, .47), boca=36, c='antojo', cab=(-18, 0, 0), mira=(0, 0)), 's', .26), (4.12, dict(oni=boc(.602, .340), mD=con_(.602, .372), boca=4, cab=(8, 0, 0), cach=1.5, c='feliz', comis=1), 'A', .10), (4.14, dict(oni=lugar('cabeza', (.02, .602, .28), s=.002)), 'l', .03), (4.45, dict(cab=(-6, 0, -5), mD=mano((.060, .420, .215), 'pecho', (-1, -.1, .1), (0, 0, -1), 'plana'))), (4.72, dict(cach=.8, buche=1.8, c='sereno'), 'f', .15), (4.90, dict(buche=1), 'f', .15), (4.95, dict(mI=jala_mascara(.530)), 's', .2), (5.12, dict(mI=jala_mascara(.615), masc=0), 's', .15), (5.13, dict(masc=1, comis=0, c='normal'), 'p', .02), (T - .02, dict(GUARDIA_, oni=lugar('Cadera', tuple(m.oni), s=.002)), 's', .36), (T, dict(onim=0), 'p', .02)]
    def ex(t, q):
        o = {}
        for a, b in ((M1 + .1, 3.0), (4.2, 4.62)):
            if a < t < b: k = pulso(t, a, a + .12, b - .12, b); s = math.sin((t - a)*17); o.update({'+cach': (.16*s*k, -.16*s*k), '+boca': 3.5*(1 + math.sin((t - a)*17*2))*.5*k, '+cab': (1.6*math.sin((t - a)*34)*k, 0, 2.4*s*k)})
        if t > T - .20: o['oni'] = [(1.0, lugar('Cadera', tuple(m.oni), s=max(.002, k1(t, (T - .2, 0), (T - .02, 1, 'r')))))]; o['onim'] = 0
        return o
    G = [(3.35, dict(gojo=1, gcab=(10, 12, 0))), (3.62, dict(gcab=(-6, -40, 0), gI=(-70, 0, 30), gojo=0)), (4.3, dict(gcab=(0, 0, 0), gI=(0, 0, 0)))]
    def fx(t, c):
        p = c.espacio('cabeza')[1]((.02, .60, .40)); o = corazones(t, 1.98, 1.05, (0, .98, .22), 3); mig = [bocanada(t, s, p, .10, (n, n + 3), .40, .16, -.10, .5, 'FxPolvo') for s, n in ((M1, 0), (4.12, 3))]; return une(o, *mig, dict(FxBaba=dict(s=.9*pulso(t, 1.0, 1.4, M1 - .1, M1), d=(0, 0, 0))), dict(FxBrillo0=dict(p=c.pos['Onigiri'] + V(.04, .06, .05), s=1.0*campana(t, 1.05, .16), g=(0, 0, t*200))))
    return T, actuar(K + G, ex, fx, pestañea=(.55, 2.9, 3.75, 5.2))

def camuflaje(m):
    """Se esconde tras un telón pintado. Se le ve todo menos la barriga."""
    T = 6.0; q = .062; ma = lambda y=.62, z=.36, a=0: (y, z, a)
    man = lambda l, y, z: ref(l, mano((.335, y, z), 'raiz', (-.2, .5, .7), (-.3, -1, .2), 'agarra', codo=(1, -.7, 0)))
    y_ = lambda t: k1(t, (.45, .30), (.75, .92, 'r'), (1.0, .84), (1.45, .70), (1.62, .645), (2.40, .645), (2.52, .70), (3.9, .70), (4.2, .635), (5.05, .635)); z_ = .355
    K = [(0, {}), (.30, dict(c='alerta', mira=(28, 0), cab=(-4, 22, 0)), 's', .2), (.75, dict(c='astuto', cab=(-6, 0, 0), mira=(0, 0))), (1.35, dict(cad=(0, -.105, 0), cadg=(8, 0, 0), pec=(10, 0, 0), cab=(-14, 0, 0), pD=pie(.03, 0, .02, 14), pI=pie(-.03, 0, .02, -14)), 's', .4), (1.75, dict(mira=(32, -4), c='alerta'), 'f', .1), (2.15, dict(mira=(-32, -4)), 'f', .1), (2.45, dict(mira=(-20, -4), c='astuto'))]
    M0 = 2.5
    for i in range(4): a = M0 + .34*i; x = -.10*(i + 1); K += [(a + .30, dict(raiz=(x, .0, 0)), 's', .24)]
    K += [(4.15, dict(mira=(0, 0), c='sorpresa', cad=(0, -.09, 0))), (4.35, dict(mira=((-28, 34), (28, 34)), cab=(-10, 0, 0))), (4.95, dict(c='vacio', mira=(0, 0))), (5.05, dict(cad=(0, -.02, 0)), 's', .2), (5.35, dict(c='astuto', raiz=(-.36, .10, 0), mD=mano((.36, .60, .16), 'pecho', (.6, .8, .2), (0, 0, 1), 'abierta'), mI=mano((-.36, .60, .16), 'pecho', (-.6, .8, .2), (0, 0, 1), 'abierta')), 'd', .16), (T, dict(GUARDIA_, raiz=(0, 0, 0)), 's', .42)]
    G = [(3.6, dict(gojo=1, gcab=(0, 0, 8)), 'd', .1), (3.80, dict(gI=(-120, 0, -30)), 'f', .2)] + [(3.95 + .14*i, dict(gI=(-120, 0, -30 + (34 if i % 2 == 0 else 0))), 'f', .12) for i in range(8)] + [(5.3, dict(gI=(0, 0, 0), gojo=0, gcab=(0, 0, 0)))]
    def ex(t, qq):
        o = {}; y = y_(t); k = sube(t, .40, .70)
        if .28 < t < 5.12: w = pulso(t, .28, .55, 5.02, 5.12); o['mD'] = [(1 - w, qq['mD'][-1][1]), (w, man('D', y, z_))] if w < 1 else [(1, man('D', y, z_))]; o['mI'] = [(1 - w, qq['mI'][-1][1]), (w, man('I', y, z_))] if w < 1 else [(1, man('I', y, z_))]
        if M0 < t < 3.95:
            u = (t - M0)/.34; s = math.sin(math.pi*(u % 1)); n = int(u) % 2; o['+raiz'] = (0, .022*s, 0); o['pD' if n else 'pI'] = [(1, pie((.03 if n else -.03) - .05*s, .06*s, .02, 14 if n else -14, 24*s))]
        return o
    def fx(t, c):
        o = {}
        if .40 < t < 5.45:
            y = y_(t); k = k1(t, (.40, .15), (.72, 1.0, 'r')); r = float(c.pr[0]); b = max(0, t - 5.08); o['FxManta'] = dict(p=(r + 1.1*b, y + .5*b - 3.2*b*b, z_ + .055 + .5*b), g=(-6 + 5*math.sin(t*2.3) - 300*b, 3*math.sin(t*1.9) + 200*b, 2*math.sin(t*3.1)), s=(k, k*(1 if b == 0 else max(.05, 1 - 2.4*b)), k))
        o['FxPregunta'] = dict(p=(-.40, 1.22, .06), s=0.002); return une(o, dice('FxExclama', t, 4.32, 4.92, (-.20, 1.16, .16), .9), sudor(t, 4.35, 5.1), polvo(t, 5.62, (-.18, 0, 0), .2, s=.5))
    return T, actuar(K + G, ex, fx, pestañea=(1.1, 1.95, 2.42, 4.6))

def siesta(m):
    """Duerme parado con ojos falsos pintados en los párpados: así nadie se da cuenta."""
    T = 4.0
    def ex(t, q):
        w = TAU*t/T; s = math.sin(w); r = .5 - .5*math.cos(w); ca = campana((t + 2) % T, 2.0 + 1.02, .5); return dict(aire=r*1.6, cad=(.018*s, -.045 - .012*r, 0), cadg=(7, 0, 2.5*s), cin=(5, 0, 2*s), pec=(9 - 5*r, 3*s, -3*s), cab=(12 - 9*r + 4*math.sin(w*2), 5*s, 9*math.sin(w - .5)), falso=1.0, up=-15, lo=8, parp=0, ceno=0, ceja=(3 + 3*r, -8), buche=1 + .75*r, cach=.8 + .10*r, boca=5*r, viento=.03,
                    mD=[(1, mano((.235, .225 + .008*r, .060), 'pecho', (.10, -1, .25), (-1, 0, 0), 'suave', codo=(.6, -.2, -.9)))], mI=[(1, mano((-.235, .225 + .008*r, .060), 'pecho', (-.10, -1, .25), (1, 0, 0), 'suave', codo=(-.6, -.2, -.9)))], gri=(0, 16 + 4*s, 0, 7*math.sin(w - 1)), gcab=(28 - 8*r, 0, 6*s), gD=(6*s, 0, 0))
    def fx(t, c): r = .5 - .5*math.cos(TAU*t/T); o = zetas(t, T); o['FxMoco'] = dict(s=.30 + .85*r, g=(0, 0, 4*math.sin(t*9)*r)); o['FxBaba'] = dict(s=.75 + .3*r); return o
    return T, actuar([(0, {})], ex, fx, base_=dict(pD=pie(.02, 0, .02, 12), pI=pie(-.02, 0, .02, -12)), vive=0)

def regaño(m):
    """El maestro lo reta, el sapo llora, el maestro se arrepiente. Final feliz."""
    T = 7.6; fr = lugar('cabeza', (0, .800, .310), giro(16, 180, 0)); lado_ = ((-26, 14), (26, 14))
    K = [(0, {}), (.55, dict(c='sorpresa', mira=((-20, 30), (20, 30))), 'f', .1), (1.05, dict(mira=lado_, cab=(-6, 0, 0))), (1.45, dict(c='miedo', cab=(-10, 0, 0), cad=(0, -.05, 0), pec=(-4, 0, 0), mira=lado_, mD=mano((.045, .440, .235), 'pecho', (-.75, .3, .4), (0, -.5, -1), 'suave'), mI=mano((-.045, .430, .235), 'pecho', (.75, .3, .4), (0, -.5, -1), 'suave')), 's', .3), (2.35, dict(c='triste', cad=(0, -.09, 0), cab=(8, 0, 0), pec=(10, 0, 0), mira=((-20, 10), (20, 10)), pD=pie(-.01, 0, .02, -16), pI=pie(.01, 0, .02, 16)), 's', .4), (2.85, dict(buche=1.5, cach=1.0)), (3.05, dict(c='llora', masc=1, boca=20, cab=(-22, 0, 0), buche=1), 'f', .15),
         (4.10, dict(boca=12, mD=mano((.165, .800, .320), 'cabeza', (-.7, .6, -.2), (0, -.2, -1), 'puno', codo=(1, -.5, .2))), 's', .28), (4.55, dict(mI=mano((-.165, .800, .320), 'cabeza', (.7, .6, -.2), (0, -.2, -1), 'puno', codo=(-1, -.5, .2)), boca=6, cab=(4, 0, 0)), 's', .28), (5.15, dict(c='triste', boca=0, mira=lado_, cab=(-2, 0, 0), mD=mano((.045, .440, .235), 'pecho', (-.75, .3, .4), (0, -.5, -1), 'suave'), mI=mano((-.045, .430, .235), 'pecho', (.75, .3, .4), (0, -.5, -1), 'suave')), 's', .3), (5.75, dict(c='feliz', cad=(0, -.01, 0), pec=(-2, 0, 0), cab=(-8, 0, 8), mD=mejilla('D'), mI=mejilla('I'), pD=pie(-.01, 0, .02, -12), pI=pie(.01, 0, .02, 12)), 's', .3), (7.10, dict(cab=(-6, 0, 0), c='normal')), (T, dict(GUARDIA_), 's', .42)]
    G = [(.22, dict(gojo=1, gcab=(0, 30, 0)), 'f', .12), (.45, dict(gri=(-.006, 20, 0, 0))), (.95, dict(grillo=dict(fr, arco=.20), gri=(0, 0, 0, 0), gcab=(10, 0, 0)), 's', .42), (4.25, dict(gcab=(24, 0, 0), gD=(0, 0, 0))), (4.75, dict(gcab=(-6, 0, 0), gI=(-20, 0, 0))), (5.10, dict(gri=(0, 26, 0, 0), gI=(-88, 0, 0)))] + [(5.30 + .2*i, dict(gI=(-88 + (30 if i % 2 == 0 else 0), 0, 0)), 'f', .16) for i in range(6)] + [(6.55, dict(gri=(0, 0, 0, 0), gI=(0, 0, 0))), (7.05, dict(grillo=dict(CASA_, arco=.20), gojo=0), 's', .40)]
    def ex(t, q):
        o = {}
        if 1.05 < t < 3.0: k = pulso(t, 1.05, 1.2, 2.85, 3.0); s = math.sin((t - 1.05)*13); o.update({'+gD': (-52*k - 30*s*k, 0, 0), '+gri': (.010*abs(s)*k, 5*s*k, 7*math.sin(t*5)*k, 0), '+gcab': (6*s*k, 0, 6*math.sin(t*9)*k)})
        if 1.4 < t < 3.0: o['+cab'] = (0, 0, 1.2*math.sin(t*38))
        if 3.05 < t < 4.6: k = pulso(t, 3.05, 3.2, 4.4, 4.6); s = math.sin((t - 3)*21); o.update({'+cad': (0, .012*s*k, 0), '+pec': (3*s*k, 0, 0), '+boca': 5*s*k, '+cab': (3*s*k, 0, 3*math.sin(t*6)*k), '+buche': .3*max(0, s)*k})
        if 5.8 < t < 7.0: k = pulso(t, 5.8, 6.0, 6.8, 7.0); o.update({'+cab': (0, 0, 8*math.sin((t - 5.8)*7.5)*k), '+cad': (.02*math.sin((t - 5.8)*7.5)*k, .008*math.sin((t - 5.8)*15)*k, 0)})
        return o
    fx = lambda t, c: une(lagrimas(t, 3.0, 4.95, 1.25), {'FxVena': dict(s=0.002)}, corazones(t, 5.70, 1.35, (0, 1.10, .16), 4, .30), rubor(t, 5.7, 7.2), sudor(t, 1.45, 2.4), chispa(3, t, 1.12, c.espacio('cabeza')[1]((.08, .98, .33)), .7))
    return T, actuar(K + G, ex, fx, pestañea=(.9, 1.9, 2.6, 5.3, 7.2))

def jutsu_fallido(m):
    """Jutsu de invisibilidad: funciona perfecto. Se olvidó del maestro."""
    T = 5.6; P0, P1 = 1.42, 3.92; ai = V(0, .875 - .01, .061)
    K = [(0, {}), (.25, dict(c='concentra', cad=(0, -.05, 0), cab=(4, 0, 0), pec=(6, 0, 0), cadg=(0, 0, 0), **junta_manos()), 's', .25), (.50, junta_manos((0, .47, .28), (.75, .60, .2), 'dos'), 's', .12), (.72, junta_manos((0, .52, .27), (-.75, .60, .2), 'puno'), 's', .12), (.94, junta_manos((0, .46, .29), (0, .1, 1), 'plana'), 's', .12), (1.18, dict(junta_manos((0, .53, .28)), cad=(0, -.02, 0), pec=(-4, 0, 0), cab=(-8, 0, 0)), 's', .14), (P0, dict(vis=1, c='furia'), 'f', .15), (P0 + .03, dict(vis=0), 'p', .02), (P1, dict(vis=0), 'f', .1), (P1 + .03, dict(vis=1, c='sorpresa', mira=((-26, 34), (26, 34)), cad=(0, -.06, 0), cab=(-16, 0, 0), pec=(-4, 0, 0), mD=mano((.34, .60, .16), 'pecho', (.35, .9, .2), (-.4, .2, .8), 'abierta'), mI=mano((-.34, .60, .16), 'pecho', (-.35, .9, .2), (.4, .2, .8), 'abierta')), 'p', .02), (P1 + .16, dict(cad=(0, -.10, 0), aplasta=.93), 'f', .08), (P1 + .32, dict(cad=(0, 0, 0), aplasta=1), 'f', .15), (P1 + .55, dict(c='feliz', cab=(-10, 0, 6), mira=(0, 0), masc=1)), (T, dict(GUARDIA_), 's', .46)]
    G = [(P0 + .55, dict(gojo=1), 'p', .02), (P0 + .75, dict(gcab=(34, 0, 0))), (P0 + 1.05, dict(gcab=(0, 0, 0))), (P0 + 1.30, dict(gcab=(0, 0, 0))), (P0 + 1.55, dict(gD=(-50, 0, 0), gcab=(30, 14, 0)), 'f', .15)] + [(P0 + 1.68 + .12*i, dict(gD=(-50 + (45 if i % 2 == 0 else 0), 0, 0)), 'f', .11) for i in range(4)] + [(P0 + 2.22, dict(gcab=(-6, 0, 0), gD=(0, 0, 0))), (P1 + .05, dict(gcab=(-20, 0, 0), gI=(-130, 0, -20), gD=(-110, 0, 20)), 'f', .1), (P1 + .5, dict(gI=(0, 0, 0), gD=(0, 0, 0), gcab=(0, 0, 0))), (P1 + .9, dict(gojo=0))]
    def ex(t, q):
        if P0 <= t < P1 + .06: caida = max(0, t - (P1 - .16)); return dict(grillo=[(1.0, lugar('mundo', (0, .915 - 3.0*caida**2, .068)))])
        return {}
    def fx(t, c):
        o = {}
        for i, a in enumerate((.44, .66, .88, 1.12)): o.update(chispa(i, t, a, (0, .50, .40), .9, .16))
        return une(o, bocanada(t, P0 - .12, (0, .50, .10), .42, s=2.0), bocanada(t, P1 - .16, (0, .45, .10), .44, s=2.1), dice('FxPuf', t, P0, P0 + .6, (.40, .95, .30), 1.3), dice('FxPregunta', t, P0 + 1.0, P0 + 1.55, (.12, 1.14, .08), .55), dice('FxExclama', t, P1 - .30, P1 - .02, (.02, 1.16, .08), .6), corazones(t, P1 + .55, .85, (0, 1.08, .16), 2, .5))
    return T, actuar(K + G, ex, fx, pestañea=(P1 + .5,))


# ------------------------------------------------------------------------------ moverse
def _pisada(f, apoyo, largo, alto, talon=(0, 0)):
    """Dónde va un pie en la fase f: pegado al piso mientras apoya, en el aire después. Devuelve (z, y, talón)."""
    f %= 1.0
    if f < apoyo: u = f/apoyo; return largo*(.5 - u), 0.0, talon[0] + (talon[1] - talon[0])*suave(max(0, u*1.6 - .6))
    u = (f - apoyo)/(1 - apoyo); s = suave(u); return largo*(s - .5), alto*math.sin(math.pi*u)**.8, talon[1]*(1 - u) + talon[0]*u + 18*math.sin(math.pi*u)
def caminar(m):
    """De puntillas, con las manos de «no estoy aquí»."""
    T = 1.24
    def ex(t, q):
        w = TAU*t/T; o = {}
        for l, g, f in (('D', 1, 0.0), ('I', -1, .5)): z, y, ta = _pisada(t/T + f, .56, .36, .150, (18, 34)); o['p' + l] = [(1, pie(g*-.030, y, z, g*6, ta))]
        r = math.sin(w); b = math.cos(w*2); mi = dardo(t, (0, (26, 0)), (.46, (-26, 0)), (1.10, (26, 0)), (9, (26, 0))); o.update(aire=.5 + .3*r, cad=(.030*math.cos(w - .5), -.030 + .018*b, 0), cadg=(15, 8*r, 4*math.cos(w)), cin=(5, -5*r, -2*math.cos(w)), pec=(10 + 2*b, -8*r, -3*math.cos(w)), cab=(-24 + 2*math.cos(w*2 + 1), 6*r + mi[0]*.35, 4*math.cos(w - .6)), mira=mi, gri=(.004*max(0, b), 6 + 3*b, 0, 5*r), gcab=(8 + 5*math.cos(w*2 + 1), 0, 0), viento=.12,
                 mD=[(1, mano((.205, .500 + .030*math.sin(w), .235 + .035*r), 'pecho', (.10, -.25 + .5*math.sin(w), 1), (-.1, -1, -.1), 'garra', codo=(.9, -.3, -.2)))], mI=[(1, mano((-.205, .500 - .030*math.sin(w), .235 - .035*r), 'pecho', (-.10, -.25 - .5*math.sin(w), 1), (.1, -1, -.1), 'garra', codo=(-.9, -.3, -.2)))]); return o
    return T, actuar([(0, dict(c='astuto'))], ex, vive=0)
def correr(m):
    """Carrera ninja: tronco adelante, brazos atrás, cintas al viento."""
    T = .46
    def ex(t, q):
        w = TAU*t/T; o = {}
        for l, g, f in (('D', 1, 0.0), ('I', -1, .5)): z, y, ta = _pisada(t/T + f, .34, .56, .190, (-6, 46)); o['p' + l] = [(1, pie(g*-.055, y, z - .10, g*2, ta))]
        r = math.sin(w); b = math.cos(w*2 + .5); o.update(raiz=(0, .012 + .020*b, 0), cad=(0, -.030, .02), cadg=(30, 10*r, 4*math.cos(w)), cin=(8, -7*r, 0), pec=(10 + 2*b, -9*r, -3*math.cos(w)), cab=(-46 + 3*math.cos(w*2 + 1.4), 4*r, 3*math.cos(w)), aire=.6, gri=(.006*max(0, b), -14 + 4*b, 0, 0), gcab=(12, 0, 4*r), viento=1.35 + .15*math.sin(w), gI=(-70, 0, 0),
                 mD=[(1, mano((.265, .555 + .012*b, -.300), 'pecho', (.12, .10, -1), (0, 1, .1), 'plana', codo=(.6, .5, -.3)))], mI=[(1, mano((-.265, .555 - .012*b, -.300), 'pecho', (-.12, .10, -1), (0, 1, .1), 'plana', codo=(-.6, .5, -.3)))]); return o
    def fx(t, c):
        o = {}
        for i, f in enumerate((.34, .84)): o.update({k: v for k, v in polvo(t if t >= f*T else t + T, f*T, (.05*(1 - 2*i)*-1, 0, -.35), .13, (i*4, i*4 + 4), .30, .50, dirige=(0, .06, -.35)).items()})
        return o
    return T, actuar([(0, dict(c='concentra', gojo=1))], ex, fx, vive=0)
def acechar(m):
    """Agazapado, con el kunai al revés y los ojos clavados en la presa."""
    T = 1.5; kd = kunai_en(m, 'D')
    def ex(t, q):
        w = TAU*t/T; o = {}
        for l, g, f in (('D', 1, 0.0), ('I', -1, .5)): z, y, ta = _pisada(t/T + f, .64, .32, .075, (4, 26)); o['p' + l] = [(1, pie(g*.075, y, z, g*16, ta))]
        r = math.sin(w); b = math.cos(w*2); o.update(cad=(.035*math.cos(w - .5), -.135 + .008*b, 0), cadg=(26, 9*r, 5*math.cos(w)), cin=(8, -6*r, 0), pec=(14, -6*r, -5*math.cos(w)), cab=(-46, -3*r, 0), aire=.5 + .4*math.sin(w*2), viento=.10, gri=(0, 14, 0, 4*r), gcab=(-6, 0, 0), ceja=(-13 + 2*r, 20),
                 mI=[(1, mano((-.235, .160 + .030*max(0, r), .300 - .10*math.cos(w)), 'raiz', (-.10, -.25, 1), (.1, -1, 0), 'abierta', codo=(-1, .1, -.2)))]); return o
    return T, actuar([(0, dict(c='concentra', gojo=1, k0=kd, mD=arma('D', (.250, .420, .250), (-.80, .05, .60), (-.55, -.2, -.8), 'raiz', codo=(1, -.1, -.3))))], ex, vive=0)
def te_vio(m):
    """¡Un intruso! Gira la cabeza de golpe, se le encienden los ojos y saca los kunais."""
    T = 2.1; kd, ki = kunai_en(m, 'D'), kunai_en(m, 'I')
    K = [(0, {}), (.10, dict(c='alerta', mira=(-26, 0)), 'f', .06), (.30, dict(c='susto', mira=(0, 0), cab=(-10, 0, 0), pec=(-8, 0, 0), cad=(0, .02, -.02), aplasta=1.05), 'D', .12), (.62, dict(mD=funda(), pec=(6, -12, 0), cab=(-6, 10, 0), aplasta=1, cad=(0, -.05, 0)), 's', .22), (.63, dict(k0=kd, k1=lugar('manoD', kd['p'], kd['g'])), 'p', .02), (.86, dict(mD=mano((.10, .60, .34), 'raiz', (-.6, .5, .3), (-.4, -.2, -1), 'agarra'), mI=mano((-.06, .56, .36), 'raiz', (.5, .5, .3), (.3, 0, -1), 'agarra')), 's', .20), (.87, dict(k1=ki), 'l', .05),
         (1.10, dict(c='furia', cad=(0, -.10, 0), cadg=(12, -10, 0), pec=(10, 12, 0), cab=(-20, 0, 0), pD=pie(.075, 0, -.10, 22), pI=pie(-.070, 0, .13, -8), mD=arma('D', (.370, .440, .060), (.15, -.35, -.9), (-.2, -1, .3), codo=(1, .1, -.6)), mI=arma('I', (-.150, .400, .470), (.95, .15, .30), (0, -.25, -1), codo=(-1, -.2, .1))), 's', .20), (1.62, dict(cad=(0, -.105, .01))), (1.88, dict(k0=None, k1=None, mD=funda(), c='enojo'), 's', .20), (T, dict(GUARDIA_), 's', .22)]
    G = [(.30, dict(gojo=1, gri=(.03, -10, 0, 0)), 'd', .08), (.52, dict(gri=(0, 0, 0, 0))), (1.05, dict(gD=(-90, 0, 0), gcab=(-6, 0, 0))), (1.7, dict(gD=(0, 0, 0))), (2.0, dict(gojo=0))]
    fx = lambda t, c: une(dice('FxExclama', t, .24, .90, (0, 1.22, .10), 1.35, tiembla=.004), dict(FxBrillo0=dict(p=c.espacio('manoI')[1](m.mano['I']['t']*-.13), s=1.3*campana(t, 1.16, .16), g=(0, 0, t*300))), polvo(t, 1.02, (0, 0, .0), .32))
    return T, actuar(K + G, None, fx, pestañea=(1.5,))
def voltereta(m):
    """Mortal hacia atrás para esquivar."""
    T = 1.05
    K = [(0, {}), (.16, dict(cad=(0, -.13, .02), cadg=(16, 0, 0), pec=(10, 0, 0), cab=(-14, 0, 0), aplasta=.94, c='concentra', mD=mano((.30, .30, -.16), 'pecho', (.2, -.6, -.7), (-1, 0, 0), 'abierta'), mI=mano((-.30, .30, -.16), 'pecho', (-.2, -.6, -.7), (1, 0, 0), 'abierta')), 's', .16), (.26, dict(cad=(0, .02, 0), cadg=(-6, 0, 0), aplasta=1.08, pec=(-10, 0, 0), mD=mano((.34, .78, .06), 'raiz', (.1, 1, 0), (-1, 0, 0), 'abierta'), mI=mano((-.34, .78, .06), 'raiz', (-.1, 1, 0), (1, 0, 0), 'abierta'), pD=pie(.0, .0, .0, 8, 60), pI=pie(.0, .0, .0, -8, 60)), 'd', .10), (.40, dict(aplasta=1, cadg=(26, 0, 0), pec=(24, 0, 0), cab=(16, 0, 0), pD=pie(-.03, .20, .16, 0, 30), pI=pie(.03, .20, .16, 0, 30), mD=mano((.235, .30, .20), 'raiz', (-.3, -.4, .8), (-1, 0, 0), 'puno'), mI=mano((-.235, .30, .20), 'raiz', (.3, -.4, .8), (1, 0, 0), 'puno')), 's', .14), (.66, dict(pD=pie(.06, .02, .02, 14, 20), pI=pie(-.06, .02, .02, -14, 20), cadg=(0, 0, 0), pec=(0, 0, 0), cab=(0, 0, 0), mD=mano((.40, .50, .04), 'raiz', (1, .1, 0), (0, -1, 0), 'abierta'), mI=mano((-.40, .50, .04), 'raiz', (-1, .1, 0), (0, -1, 0), 'abierta')), 's', .14), (.76, dict(cad=(0, -.13, 0), aplasta=.90, cadg=(14, 0, 0), cab=(-16, 0, 0), pD=pie(.06, 0, -.04, 14), pI=pie(-.06, 0, .06, -14)), 'D', .08), (.86, dict(aplasta=1)), (T, dict(GUARDIA_), 's', .24)]
    ex = lambda t, q: dict(raiz=(0, max(0, .62*math.sin(math.pi*lim((t - .24)/.44))), -.16*pulso(t, .22, .60, .72, T)), gir=(-360*k1(t, (.25, 0), (.67, 1, 's')) if t < .67 else 0, 0, 0), eje=(0, .42, 0), viento=0)
    return T, actuar(K, ex, lambda t, c: une(polvo(t, .23, (0, 0, 0), .26, (0, 5)), polvo(t, .69, (0, 0, -.14), .32, (5, 10))), pestañea=(.9,))


# ------------------------------------------------------------------------------ recibir y terminar
def golpe(m):
    T = .62; K = [(0, {}), (.07, dict(c='dolor', cab=(-20, 14, 10), pec=(-14, 12, 0), cin=(-6, 6, 0), cad=(0, -.03, -.05), aplasta=.95, boca=12, mD=mano((.33, .44, .10), 'pecho', (.7, .2, .5), (0, -1, 0), 'abierta'), mI=mano((-.30, .52, .20), 'pecho', (-.6, .7, .3), (0, 0, 1), 'abierta')), 'D', .07), (.24, dict(cab=(4, 0, -4), pec=(6, 0, 0), aplasta=1.02, cad=(0, -.05, -.03), boca=2, c='enojo'), 'f', .16), (T, dict(GUARDIA_, aplasta=1), 's', .30)]
    return T, actuar(K + [(.06, dict(gri=(.05, -24, 0, 12), gojo=1), 'd', .06), (.26, dict(gri=(0, 0, 0, 0)), 'a', .18), (.55, dict(gojo=0))], None, lambda t, c: une(chispa(0, t, .0, (.04, .66, .36), 1.7, .20), chispa(1, t, .03, (.18, .78, .34), .9, .18)))
def golpe_fuerte(m):
    """Sale volando, rueda y frena clavando los dedos en el piso."""
    T = 1.75
    K = [(0, {}), (.07, dict(c='equis', cab=(-26, 0, 0), pec=(-26, 0, 0), cin=(-10, 0, 0), boca=30, mD=mano((.32, .52, .32), 'raiz', (.2, .2, 1), (0, -1, 0), 'abierta'), mI=mano((-.32, .52, .32), 'raiz', (-.2, .2, 1), (0, -1, 0), 'abierta'), pD=pie(0, .05, .16, 6, -30), pI=pie(0, .05, .16, -6, -30)), 'D', .07), (.62, dict(cadg=(24, 0, 0), pec=(22, 0, 0), cab=(14, 0, 0), pD=pie(-.02, .16, .12, 0, 20), pI=pie(.02, .16, .12, 0, 20), mD=mano((.24, .30, .20), 'raiz', (-.3, -.3, .8), (-1, 0, 0), 'puno'), mI=mano((-.24, .30, .20), 'raiz', (.3, -.3, .8), (1, 0, 0), 'puno')), 's', .3), (.86, dict(cad=(0, -.13, 0), cadg=(26, 0, 0), pec=(20, 0, 0), cab=(-34, 0, 0), aplasta=.90, c='enojo', boca=4, pD=pie(.09, 0, -.10, 22), pI=pie(-.09, 0, .10, -16), mD=mano((.235, .100, .300), 'raiz', (.1, -.45, .9), (0, -1, -.3), 'garra', codo=(1, .3, -.2)), mI=mano((-.30, .48, -.18), 'raiz', (-.5, .3, -.8), (0, 1, 0), 'abierta')), 'D', .10), (.98, dict(aplasta=1)), (1.36, dict(cab=(-30, 0, 0))), (T, dict(GUARDIA_), 's', .36)]
    ex = lambda t, q: dict(raiz=(0, .46*math.sin(math.pi*lim(t/.78))**.9, k1(t, (0, 0), (.78, -.62, 'l'), (1.20, -.86, 'd'), (1.40, -.86), (T, 0, 's'))), gir=(-360*k1(t, (.10, 0), (.76, 1, 'l')) if t < .76 else 0, 0, 0))
    G = [(.05, dict(gojo=1)), (1.7, dict(gojo=0))]
    return T, actuar(K + G, ex, lambda t, c: une(chispa(0, t, 0, (.02, .62, .38), 2.3, .22), chispa(1, t, .03, (.22, .80, .34), 1.2, .2), chispa(2, t, .05, (-.20, .50, .34), 1.0, .2), aro(0, t, 0, (0, .60, .36), (.1, .6), .28), polvo(t, .78, (0, 0, -.60), .36, (0, 5))))
def aturdido(m):
    T = 1.8
    def ex(t, q):
        w = TAU*t/T; s, c = math.sin(w), math.cos(w); return dict(cad=(.040*s, -.05 + .008*math.cos(w*2), .02*c), cadg=(6*c, 0, 6*s), pec=(8*c, 4*s, 6*s), cab=(12*c, 6*s, 14*s), boca=8 + 3*math.cos(w*2), comis=-.3, buche=1.1, mareo=1, mira=(0, 0), pec_=0, gri=(0, 10*c, 0, 14*s), gcab=(10*c, 0, 16*s), gojo=1, viento=.05) | dict(mD=[(1, mano((.27, .25, .10 + .04*c), 'pecho', (.2, -1, .3), (-1, 0, 0), 'suave'))], mI=[(1, mano((-.27, .25, .10 - .04*c), 'pecho', (-.2, -1, .3), (1, 0, 0), 'suave'))])
    def fx(t, c):
        o = {}
        for i in range(4): a = TAU*(t/T + i/4); o[f'FxEstrella{i}'] = dict(p=c.espacio('cabeza')[1]((.30*math.cos(a), 1.06 + .03*math.sin(a*2), .05 + .24*math.sin(a))), g=(0, 0, t*200 + i*40), s=.62)
        return o
    e = lambda t, q: {k: v for k, v in ex(t, q).items() if k != 'pec_'}
    return T, actuar([(0, dict(c='mareo'))], e, fx, base_=dict(masc=1, pD=pie(.03, 0, .02, 16), pI=pie(-.03, 0, .02, -16)), vive=0)
def victoria(m):
    """Pose de ninja con humo, guiño, y la pose se le va cuando el maestro aplaude."""
    T = 4.4; P = .98; up_ = mano((.330, .800, .150), 'raiz', (.35, 1, .1), (0, 0, 1), 'dos', codo=(1, -.4, 0))
    K = [(0, {}), (.25, dict(cad=(0, -.11, 0), c='concentra', aplasta=.95, **junta_manos()), 's', .25), (.42, dict(aplasta=1.05, cad=(0, 0, 0)), 'd', .12), (P, dict(cad=(0, -.10, 0), cadg=(8, -16, 0), pec=(2, -10, -6), cab=(-12, 24, 8), aplasta=.93, c='astuto', pD=pie(.10, 0, -.10, 26), pI=pie(-.09, 0, .15, -12), mD=up_, mI=mano((-.120, .500, .300), 'pecho', (.35, .95, .15), (1, -.3, .1), 'sello', codo=(-1, -.6, 0))), 'D', .10), (P + .16, dict(aplasta=1)), (1.90, dict(up=(-10, 44), lo=(16, 46), ceja=((-6, 10), (10, -6))), 'f', .10), (2.25, dict(c='feliz')), (2.55, dict(c='antojo', mira=((-28, 34), (28, 34)), cab=(-14, 0, 0)), 's', .2), (2.95, dict(c='feliz', cad=(0, 0, 0), cadg=(0, 0, 0), pec=(-4, 0, 0), pD=pie(0, 0, 0, 10), pI=pie(0, 0, 0, -10), mD=mano((.36, .78, .10), 'raiz', (.4, 1, .1), (0, 0, 1), 'abierta'), mI=mano((-.36, .78, .10), 'raiz', (-.4, 1, .1), (0, 0, 1), 'abierta')), 's', .24), (T, dict(GUARDIA_), 's', .40)]
    def ex(t, q):
        o = dict(raiz=(0, .34*math.sin(math.pi*lim((t - .36)/.52)), 0), gir=(0, 360*k1(t, (.36, 0), (.88, 1, 'l')) if t < .88 else 0, 0))
        if 2.95 < t < 3.95: u = (t - 2.95)/.25; o['raiz'] = (0, .13*abs(math.sin(math.pi*u)), 0); o['+cab'] = (0, 0, 9*math.cos(math.pi*u)); s = abs(math.sin(math.pi*u)); o['aplasta'] = .94 + .10*s; o['pD'] = [(1, pie(.02, 0, 0, 14, 30*s))]; o['pI'] = [(1, pie(-.02, 0, 0, -14, 30*s))]
        if 2.3 < t < 3.9: s = math.sin(t*26); k = pulso(t, 2.3, 2.45, 3.75, 3.9); o['gI'] = (-80*k, 0, (14 + 16*s)*k); o['gD'] = (-60*k, 0, -(10 + 14*s)*k)
        return o
    G = [(2.25, dict(gojo=1, gri=(0, 0, 0, 0))), (3.95, dict(gojo=0))]
    return T, actuar(K + G, ex, lambda t, c: une(bocanada(t, P, (0, .10, -.10), .52, dur=1.0, s=1.35, plano=.35), dict(FxBrillo0=dict(p=c.espacio('cabeza')[1]((-.27, .97, .28)), s=1.7*campana(t, 1.95, .24), g=(0, 0, t*220))), corazones(t, 2.75, 1.2, (0, 1.15, .1), 4, .34), dict(FxBrillo1=dict(p=(.46, .95, .16), s=1.2*campana(t, 1.25, .2), g=(0, 0, t*160)))))
def muerte(m):
    """Muerte de teatro: tiembla, da un discurso, cae... y el maestro pone la flor."""
    T = 5.4; C1_ = 2.62
    K = [(0, {}), (.08, dict(c='equis', cab=(-28, 10, 8), pec=(-18, 8, 0), boca=26, cad=(0, -.03, -.05), mD=mano((.34, .52, .14), 'pecho', (.6, .6, .3), (0, 0, 1), 'abierta'), mI=mano((-.34, .52, .14), 'pecho', (-.6, .6, .3), (0, 0, 1), 'abierta')), 'D', .08), (.55, dict(c='dolor', cab=(12, 0, -6), pec=(16, 0, 0), cad=(0, -.10, -.02), boca=4, mD=mano((.045, .470, .215), 'pecho', (-.9, .3, .1), (0, 0, -1), 'plana'), mI=mano((-.045, .430, .230), 'pecho', (.9, .3, .1), (0, 0, -1), 'plana'), pD=pie(.05, 0, -.10, 20), pI=pie(-.04, 0, .06, -10)), 's', .3),
         (1.05, dict(c='triste', cab=(-24, -10, -8), mira=(0, 28), pec=(-4, -10, 0), mI=mano((-.200, .800, .290), 'raiz', (-.2, 1, .5), (.5, .2, .7), 'abierta', codo=(-1, -.6, 0)), boca=10), 's', .34), (1.60, dict(cad=(.02, -.13, 0), pec=(4, 4, 6), cab=(-16, 8, 12)), 's', .4), (2.0, dict(c='llora', boca=16)), (2.25, dict(mira=(0, 0), cab=(-20, 0, -4), cad=(0, -.08, 0), c='vacio', boca=8, pec=(-8, 0, 0)), 's', .22),
         (C1_ - .30, dict(raiz=(0, 0, 0), gir=(0, 0, 0)), 'f', .1), (C1_, dict(gir=(-90, 0, 0), raiz=(0, -.225, -.30), cad=(0, 0, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(0, 0, 0), cab=(-6, 0, 0), pD=pie(.06, .03, .02, 24, 20), pI=pie(-.06, .03, .02, -24, 20), mD=mano((.42, .52, -.02), 'raiz', (1, .15, 0), (0, 0, 1), 'suave'), mI=mano((-.42, .52, -.02), 'raiz', (-1, .15, 0), (0, 0, 1), 'suave')), 'A', .30), (C1_ + .05, dict(c='equis', boca=24, aplasta=1.0), 'D', .05), (C1_ + .14, dict(raiz=(0, -.190, -.31)), 'd', .09), (C1_ + .26, dict(raiz=(0, -.225, -.32)), 'a', .12), (C1_ + .35, dict(boca=14, masc=0, cab=(-4, 14, 10)), 's', .2), (C1_ + .30, dict(masc=0), 'p', .01), (4.0, dict(pD=pie(.06, .10, .02, 24, -10)), 's', .10), (4.12, dict(pD=pie(.06, .03, .02, 24, 20)), 's', .10), (4.24, dict(pD=pie(.06, .08, .02, 24, -10)), 's', .10), (4.36, dict(pD=pie(.06, .03, .02, 24, 20)), 's', .10)]
    pan = lugar('mundo', (0, .345, -.62), giro(0, 0, 0)); sal = C1_ - .16
    E0 = lugar('mundo', (.02, .024, -.72), disco((0, 1, 0), 22)); K += [(C1_ - .02, dict(estrella=E0, pliega=0), 'a', .26)]
    G = [(.08, dict(gojo=1, gri=(.05, -20, 0, 0)), 'd', .07), (.35, dict(gri=(0, 0, 0, 0))), (1.1, dict(gcab=(26, 0, 0), gI=(-70, 0, 0))), (1.4, dict(gcab=(26, 20, 0))), (1.7, dict(gcab=(26, -20, 0))), (2.0, dict(gcab=(0, 0, 0), gI=(0, 0, 0)))]
    def ex(t, q):
        o = {}
        if .5 < t < 2.2: o['+cab'] = (1.4*math.sin(t*33), 0, 1.2*math.sin(t*27)); o['+mI'] = 0
        o.pop('+mI', None); y = c_pan(t)
        if t > sal: u = lim((t - sal)/.62); a = V(0, .93, .06); b = V(0, .335, -.18); p = a + (b - a)*suave(u) + Y*.42*4*u*(1 - u); o['grillo'] = [(1, lugar('mundo', tuple(p), giro(0, 0, 0)))]; o['gojo'] = 1 if t < 4.5 else 0; s = pulso(t, 3.6, 3.8, 4.35, 4.6); o['gcab'] = (24*s + 20*sube(t, 4.5, 4.8), 0, 0); o['gI'] = (-55*s, 0, 0)
        return o
    c_pan = lambda t: 0
    def cuelga_lengua(t, c):
        """La lengua se le escapa al caer y termina desparramada en el piso."""
        if t < C1_ + .04: return {}
        a = c.espacio('Mandibula')[1]((0, .668, .18)); u = k1(t, (C1_ + .04, .05), (C1_ + .20, .55, 'd'), (C1_ + .46, 1, 'a')); alto = V(-.16, .62, -.36); piso = V(-.50, .030, -.30); p = a + (alto - a)*min(1, u/.55) if u < .55 else alto + (piso - alto)*((u - .55)/.45); return lengua_(c, p, comba=(-.10, .16, .04), gordo=.075, giro_p=giro(0, -70, 0) if u > .9 else None)
    fx = lambda t, c: une(cuelga_lengua(t, c), chispa(0, t, 0, (.02, .64, .38), 1.9, .2), lagrimas(t, 1.15, 2.30, .9), polvo(t, C1_, (0, 0, -.55), .48), dict(FxFlor=dict(p=(0, k1(t, (3.55, 1.3), (4.35, .44)), .055 - .18), g=(20*math.sin(t*6)*(1 - sube(t, 4.2, 4.35)) - 35, 60*math.sin(t*3)*(1 - sube(t, 4.2, 4.35)), 20*math.cos(t*5)*(1 - sube(t, 4.2, 4.35))), s=1.7*sube(t, 3.5, 3.65))))
    return T, actuar(K + G, ex, fx, vive=.6)
def derrotado(m):
    """Vencido de verdad: de rodillas, con la banda en la mano y suspirando."""
    T = 3.2
    def ex(t, q):
        w = TAU*t/T; r = .5 - .5*math.cos(w); su = campana(t, 1.6, .7); return dict(aire=1.8*r, cad=(0, -.125 - .006*r, 0), cadg=(18, 0, 0), cin=(12, 0, 0), pec=(24 - 9*su, 0, 2*math.sin(w)), cab=(-22 - 8*su, 0, 4*math.sin(w)), mira=(6*math.sin(w), -22), buche=1 + .35*su, viento=.02, gri=(0, 8, 0, 0), gcab=(14, 14*math.sin(w), 0), gI=(-50 - 14*math.sin(w*3), 0, 0), gojo=1, up=(25 - 6*r), lo=44,
                    mD=[(1, mano((.180, .205, .245), 'raiz', (-.25, -.45, .9), (-.3, -1, 0), 'suave', codo=(1, .1, -.5)))], mI=[(1, mano((-.180, .205, .245), 'raiz', (.25, -.45, .9), (.3, -1, 0), 'suave', codo=(-1, .1, -.5)))])
    def fx(t, c): o = {'FxNube': dict(p=c.espacio('cabeza')[1]((0, .90, .06)) + V(0, .33, 0), s=1.15 + .04*math.sin(TAU*t/T), g=(0, 6*math.sin(TAU*t/T), 0))}; v = (t/T*2) % 1; o['FxLagrimaD'] = dict(d=(.02*v, -.02 - .20*max(0, v - .4)**1.5, 0), s=1.0*min(1, v/.3)*(1 if v < .9 else (1 - v)/.1)); return o
    return T, actuar([(0, dict(c='triste'))], ex, fx, base_=dict(pD=pie(.05, 0, .10, 24, rod=1.6), pI=pie(-.05, 0, .10, -24, rod=1.6)), vive=0)

GUARDIA_ = {k: GUARDIA[k] for k in ('cad', 'cadg', 'cin', 'pec', 'cab', 'cabp', 'pD', 'pI', 'mD', 'mI', 'mira', 'boca', 'comis', 'lengua', 'cach', 'buche', 'aplasta', 'gri', 'gcab', 'gD', 'gI')}; GUARDIA_['c'] = 'serio'
CASA_ = lugar("Cojin", tuple(cara_(180, 86, .024) + V(0, .016, .018)))
CLIPS = dict(Idle_loop=quieto, Espera_tentacion=tentacion, Espera_croac=croac, Espera_medita=medita, Espera_se_luce=se_luce, Espera_almuerzo=almuerzo, Espera_camuflaje=camuflaje, Siesta_loop=siesta, Espera_regano=regaño, Espera_jutsu_fallido=jutsu_fallido,
             Caminar_loop=caminar, Correr_loop=correr, Acechar_loop=acechar, Te_vio=te_vio, Voltereta=voltereta, Golpe=golpe, Golpe_fuerte=golpe_fuerte, Aturdido_loop=aturdido, Victoria=victoria, Muerte=muerte, Derrotado_loop=derrotado)
def todos():
    try: import shinobi_ataques; return {**CLIPS, **shinobi_ataques.CLIPS}
    except ImportError: return CLIPS
def animar(m, solo=None):
    L = [(n, *f(m)) for n, f in todos().items() if solo is None or n in solo]; hornear(m, L)
