"""Los ataques de la Hiena Punk contra el recluta de trapo. Cada uno está en punk_tabla.py con su daño, su estado y cómo se esquiva; aquí se actúan los
dos a la vez, y se ve qué le hace el estado al que lo recibe.

Todo va a ritmo: un tiempo dura un tercio de segundo y cuatro son un compás (1,3333 s). El primer golpe cae al empezar un compás, así el aviso parte en
«IM[0] - aviso» y la música del video calza sin tocar nada. Los clips duran compases enteros. IMP guarda el segundo de cada golpe.
La hiena mira a +z; el recluta la mira a ella. En su propio piso, +z también es «hacia la hiena».
"""
import math
import numpy as np
from marcial import *
import punk_cuerpo as L, recluta as Q, punk as Pu, punk_tabla as TB
from punk_cuerpo import tabla, SUELTA_D, LATA_I, LATA0, HOMBRO, ESPALDA, ALTO_T, NADA, NADAP
from punk import TINTAS
from punk_fx import *
from comando_ataques import rec, toque, SUELTO, AIRE, BOCARRIBA, BOCABAJO, vuela, une_k
from zorrillo_ataques import a_ciegas
from rockero_ataques import lento, arrastra, SENTON

B = TB.TIEMPO; COMPAS = 4*B; ATQ, IMP = {}, {}; TI = {n: i for i, n in enumerate(TINTAS)}
def atq(nombre, T, golpes=()):
    def dec(f): ATQ[nombre] = (round(T*COMPAS, 4), f); IMP[nombre] = tuple(round(g*B, 4) for g in golpes); return f
    return dec
def desde(nombre, i=0): return max(.02, IMP[nombre][i] - TB.DE[nombre]['aviso'])
def bolita(nombre, n=None, t=None):
    """Los segundos en que suena la bolita de la lata: los tiempos del aviso, menos el último."""
    a = TB.DE[nombre]; t = IMP[nombre][0] if t is None else t; k = int(round(a['aviso']/B)); n = min(k, 3) if n is None else n; return tuple(round(max(.05, t - B*(k - i)), 3) for i in range(n))

# ------------------------------------------------------------------------------ la hiena
def hi(x=0, z=0, yaw=0, y=0, k=1.0, **e):
    """En guardia, parada en (x, z) y mirando hacia yaw."""
    R = ry(math.radians(yaw)); o = dict(raiz=(x, y, z), gir=(0, yaw, 0))
    for l in 'DI': p = L.GUARDIA['p' + l]; v = R @ (V(*p['v'])*k); o['p' + l] = pie(x + v[0], z + v[2], yaw + p['g'][0], p['g'][1], arco=.06)
    return dict(o, **e)
POSE = dict(cad=(0, -.045, -.030), cadg=(14, 0, 0), cin=(10, 0, 0), pec=(12, 0, 0), tw=10, cab=(4, 0, 0))
VUELVE = lambda t, d=.32, x=0, z=0, yaw=0, **e: [(t, dict(dict(hi(x, z, yaw), mD=SUELTA_D, mI=LATA_I, **POSE), cola=(0, 0), **e), 's', d)]
QUIEN = lambda: [(0, dict(c='bravo'))]
cad_ = lambda x, y, z, en='raiz': lugar(en, (x, y, z))
def manda(K, t0, t1, L_=None, en='raiz', suelta=True):
    """El candado por donde diga: K = [(segundo, (x, y, z), forma)]; entre t0 y t1 manda, después cae y cuelga."""
    P = [(t, p, *(f or ('s',))) for t, p, *f in K]; o = [(0, dict(candado=None))] if t0 > 0 else []
    f = lambda c: (lambda e: (e[1](ks(c.q_t, *P)), e[0], 1.0))(c.espacio(en)); o += [(max(0, t0 - .004), dict(libre=1), 'p', .003), (t0, dict(libre=0, candado=f), 'p', .003)] + ([(t1, dict(libre=0)), (t1 + .004, dict(libre=1), 'p', .003)] if suelta else [])
    return o + [(t, dict(largo=l), *r) for t, l, *r in (L_ or [])]
def gira_candado(t0, t1, r, vueltas, c, u=(0, 1, 0), v=(0, 0, 1), f0=0.0, en='raiz', acel=False):
    """Puntos de una vuelta: centro c, ejes u y v."""
    n = max(4, int((t1 - t0)*40)); o = []
    for i in range(n + 1): w = i/n; a = TAU*(vueltas*(w**1.35 if acel else w) + f0); o.append((t0 + (t1 - t0)*w, tuple(np.asarray(c, float) + np.asarray(u, float)*r*math.cos(a) + np.asarray(v, float)*r*math.sin(a)), 'l'))
    return o
CARA_LATA = mano((-.215, 1.130, .330), 'raiz', (-.2, .9, .4), (.9, 0, .3), 'agarra', codo=(-.9, -.5, -.2))
def agita_(golpes, tinta, donde=(-.250, 1.080, .310), antes=.30):
    """Alza la lata, la agita en cada tiempo y las puntas de la cresta toman el color de lo que viene."""
    x, y, z = donde; M = lambda dy, dx=0, ar=0: mano((x + dx, y + dy, z), 'raiz', (-.15, .95, .35), (.95, .1, .3), 'agarra', codo=(-.9, -.6, -.2), arco=(-.07*ar, -.04*ar, .10*ar)); K = [(max(.0, golpes[0] - .12), dict(mI=M(.03, 0, 1)), 's', antes)]
    for i, g in enumerate(golpes): K += [(g, dict(mI=M(-.050, .012)), 'a', .09), (g + .10, dict(mI=M(.045, -.012)), 's', .10)]
    return K + [(golpes[0] + .02, dict(tinta=TI[tinta]), 'p', .01)]
def apunta(p, t, d=.14, pose='agarra', des=(-.32, .98, .30)):
    """Estira el brazo de la lata hacia p (en su cuerpo) y aprieta."""
    b = V(*des); u = uni(V(*p) - b); q = b + u*.16; return (t, dict(mI=mano(tuple(q), 'raiz', tuple(u*.55 + Y*.75), (.95, 0, .3), pose, codo=(-.9, -.5, -.3))), 's', d)
def pelu(*K): return [(t, d, *r) for t, d, *r in K]
ALETEA = lambda t, d=.5, h=.05: [(t, dict(vuelo=.8, pu=(h, 0, 0, 0)), 's', .12), (t + d, dict(vuelo=0, pu=(0, 0, 0, 0)), 's', .16)]
SE_TAPA = lambda t: [(t, dict(ala=(1.25, 1.25), pcab=(24, 0, 0), pceja=-1, pparp=.7), 's', .12)]
SE_RIE = lambda t, d=.8: [q for i in range(int(d/.16)) for q in ((t + .16*i, dict(pu=(.018, 0, 0, 0), pico=.8), 'd', .07), (t + .16*i + .08, dict(pu=(0, 0, 0, 0), pico=.2), 'a', .07))] + [(t, dict(pfel=1), 'p', .01), (t + d, dict(pfel=0, pico=0), 'p', .01)]
NADA_P = lambda t: [(t, dict(ala=(0, 0), pcab=(0, 0, 0), pceja=0, pparp=0, pfel=0, pico=0, vuelo=0, pu=(0, 0, 0, 0)), 's', .2)]
def risa_(t, d=.9, b=24): return [(t, dict(boca=b, comis=(1, 1), risa=1), 'd', .10), (t + d, dict(boca=0, risa=0), 's', .15)]
def jadea(t, n=3, cada=.2): return [q for i in range(n) for q in ((t + cada*i, dict(pec=(16, 0, 0), cad=(0, -.055, -.03)), 's', cada*.45), (t + cada*(i + .5), dict(pec=(9, 0, 0), cad=(0, -.035, -.03)), 's', cada*.45))]
def pasos_(K, alto=.10):
    """Camina: [(segundo, x, z, yaw)], un pie por vez."""
    o = []
    for i, (t, x, z, yaw) in enumerate(K): h = hi(x, z, yaw); a, b = ('pD', 'pI') if i % 2 == 0 else ('pI', 'pD'); o += [(t, {a: h[a], 'raiz': h['raiz'], 'gir': h['gir']}, 's', .26), (t + .13, {b: h[b]}, 's', .22)]
    return o

# ------------------------------------------------------------------------------ el recluta
def al_reves(x, z, D, yaw=180.0, x0=0.0):
    """De un punto del mundo al piso del recluta, que está en (x0, D) mirando hacia yaw."""
    R = ry(math.radians(yaw)).T; v = R @ V(x - x0, 0, z - D); return float(v[0]), float(v[2])
AY = lambda t, z=-.18, x=0.0, d=.16: [(t, dict(c='ay')), (t + d, dict(rec(x, z), cad=(0, -.08, -.03)), 'd', d)]
FIRME = dict(cad=(0, -.035, 0), cadg=(5, 0, 0), pec=(6, 0, 0), cab=(-2, 0, 0), mD=Q.GUARDIA['mD'], mI=Q.GUARDIA['mI'])

# ============================================================================== 1. candadazo: el básico
@atq('Candadazo', 3, (4,))
def _(IM):
    h = IM[0]; D = 2.25; t0 = desde('Candadazo'); c = bolita('Candadazo')
    LADO_ = mano((.330, .980, .080), 'raiz', (.1, .4, 1), (-1, 0, 0), 'puno', codo=(.9, -.4, -.5)); ALTO = mano((.300, 1.560, -.110), 'raiz', (0, .7, .4), (-1, 0, 0), 'puno', codo=(1, .3, -.1)); BAJA = mano((.110, .960, .560), 'raiz', (-.1, -.1, 1), (-1, 0, 0), 'puno', codo=(.9, -.3, -.3)); PISO = mano((.150, .640, .440), 'raiz', (-.1, -.6, 1), (-1, 0, 0), 'puno', codo=(.9, -.2, -.5))
    P = gira_candado(.10, 1.00, .56, 3, (.40, 1.00, .10), f0=.5, acel=True) + [(1.14, (.34, 2.02, -.42), 's'), (1.24, (.20, 2.44, .56), 'l'), (h - .02, (.02, 1.56, D - .14), 'l'), (h, (.0, 1.35, D - .20), 'l'), (h + .09, (.06, .72, D - .46), 'l'), (h + .15, (.08, .235, D - .52), 'a')]
    K = une_k([(0, dict(c='serio', largo=.60)), (.12, dict(mD=LADO_, c='astuto', comis=(.8, .2)), 's', .2), (.70, dict(c='enojo')), (1.12, dict(hi(0, -.08), mD=ALTO, tw=34, cadg=(4, 0, 0), pec=(-4, 0, 0), cin=(0, 0, 0), cad=(0, -.02, -.06), cab=(-6, 0, 0)), 's', .24), (h - .02, dict(mD=BAJA, c='esfuerzo'), 'a', .16), (h + .02, dict(hi(0, .22), tw=-26, cadg=(20, 0, 0), pec=(20, 0, 0), cin=(12, 0, 0), cad=(0, -.10, .07), cab=(10, 0, 0)), 'a', .18), (h + .14, dict(mD=PISO), 'd', .12), (h, dict(boca=24, grun=1), 'd', .06), (h + .3, dict(boca=0, grun=0))], manda(P, .10, h + .16, [(1.0, .62), (1.26, 1.55, 's', .22), (h, 1.95, 'l', .06), (h + .16, 1.95), (h + .62, .55, 's', .42)]),
              # recoge la cadena, sopla el candado y le saca brillo
              VUELVE(2.15, .40, 0, .06, c='orgullo', comis=(.9, .5)), [(2.45, dict(mD=mano((.120, 1.180, .420), 'raiz', (-.5, .7, .2), (-.4, -.2, -1), 'puno', codo=(.9, -.6, -.1)), largo=.16, c='concentra', cab=(10, -6, 0)), 's', .30), (2.60, dict(cach=(1.25, 1.25))), (2.72, dict(cach=(.85, .85), boca=8), 'a', .10), (3.02, dict(cach=(.95, .95), boca=0, c='feliz', comis=(1, 1)))], VUELVE(3.62, .34, c='serio', largo=.5, comis=(.4, .4)),
              pelu((1.0, dict(pceja=1)), (h, dict(ala=(.9, .9), pfel=1), 's', .08), (h + .5, dict(ala=(0, 0))), (3.3, dict(pfel=0, pceja=0))), ALETEA(h, .4))
    R = une_k(QUIEN(), [(.9, dict(c='duda', cab=(-6, 0, 8))), (1.2, dict(c='susto', cab=(-16, 0, 0)))], AY(h, -.10), [(h + .035, dict(aplasta=.72), 'l', .035), (h + .32, dict(aplasta=1.0), 'R', .28), (h + .5, dict(c='mareo')), (3.3, dict(c='bravo'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (30, 0, 0), (16, 0, 0), cad=(0, -.08, 0), tp=.08)]], est=[(h - .28, h + .04, 'C', 0)], fx=lambda t, C: une(marca('danio', t, t0, h, (0, D), .8), estalla(0, t, h, (0, 1.26, D - .12), 1.1, piso=False), onda('danio', t, h + .13, 0, D - .4, 1.0), chispas(t, [(h + .13, h + .22)], C, (.08, .06, D - .5), 6, 1.0), palabra_('FxClanc', t, h + .01, (-.15, 1.95, D), 1.0), mareado(t, h + .25, 2.9)))

# ============================================================================== 2. vaivén: pega solo de lejos
@atq('Vaiven', 3, (4, 6))
def _(IM):
    a, b = IM; D = 2.35; t0 = desde('Vaiven')
    AF = lambda s: mano((.44*s if s > 0 else -.20, .98, .30 if s > 0 else .44), 'raiz', (.8*s, 0, .7), (0, -1, 0), 'puno', codo=(.9, -.2, -.5))
    arco = lambda t0, t1, a0, a1, r, y0, y1, c=(.05, 0, .10): [(t0 + (t1 - t0)*i/12, (c[0] + math.sin(math.radians(a0 + (a1 - a0)*i/12))*r, y0 + (y1 - y0)*i/12, c[2] + math.cos(math.radians(a0 + (a1 - a0)*i/12))*r), 'l') for i in range(13)]
    P = gira_candado(.10, .98, .50, 2, (.42, 1.05, .05), f0=.5) + [(1.10, (1.30, 1.10, -.60), 's')] + arco(1.16, 1.50, 118, -118, D - .06, 1.00, .92) + [(1.66, (-1.35, 1.35, -.80), 'd'), (1.76, (-1.60, 1.40, -.60), 's')] + arco(1.83, 2.17, -118, 118, D - .06, 1.30, 1.36) + [(2.34, (1.30, .80, -.80), 'd')]
    K = une_k([(0, dict(c='serio', largo=.6)), (.12, dict(mD=mano((.36, 1.04, .06), 'raiz', (.1, .4, 1), (-1, 0, 0), 'puno', codo=(.9, -.4, -.5))), 's', .2), (.6, dict(c='enojo')), (1.12, dict(hi(0, -.05, 0, 0, 1.15), mD=AF(1), tw=44, cad=(0, -.08, -.03), cadg=(8, 0, 0), pec=(6, 0, 0)), 's', .24), (a, dict(mD=mano((.12, 1.00, .56), 'raiz', (0, 0, 1), (0, -1, 0), 'puno', codo=(.9, -.2, -.4)), tw=0), 'a', .18), (1.52, dict(mD=AF(-1), tw=-46), 'd', .19), (a - .06, dict(c='esfuerzo', boca=18)), (1.6, dict(boca=0)), (1.78, dict(c='enojo')), (b, dict(mD=mano((.14, 1.20, .52), 'raiz', (0, 0, 1), (0, -1, 0), 'puno', codo=(.9, -.1, -.4)), tw=0), 'a', .18), (2.18, dict(mD=AF(1), tw=46), 'd', .18)], manda(P, .10, 2.36, [(1.0, .62), (1.16, 1.9, 's', .16), (1.50, 2.05), (1.76, 1.6, 's', .2), (1.90, 2.05, 's', .1), (2.2, 2.05), (2.75, .55, 's', .4)]),
              # «¿dónde se metió?»: lo tiene abrazado a la cintura
              [(2.45, dict(c='alerta', cab=(0, 34, 0), mira=(14, 0), tw=10, cadg=(6, 0, 0), pec=(4, 0, 0), cad=(0, -.03, 0)), 's', .22), (2.80, dict(cab=(0, -34, 0), mira=(-14, 0)), 's', .24), (3.10, dict(cab=(40, 0, 0), mira=(0, -14), c='sorpresa'), 's', .18), (3.45, dict(c='verguenza', comis=(.8, .8), cab=(34, 8, 10)))], VUELVE(3.98, .30, c='serio', comis=(.4, .4), mira=(0, 0)), pelu((1.1, dict(pcab=(0, 0, 0))), (2.5, dict(pcab=(0, 40, 0), pceja=1)), (3.0, dict(pcab=(30, -20, 0), pfel=1)), (3.9, dict(pcab=(0, 0, 0), pfel=0, pceja=0))))
    zc = al_reves(0, .52, D)[1]
    R = une_k(QUIEN(), [(1.05, dict(c='susto', cab=(-6, 0, 0)))], [(a, dict(c='ay')), (a + .12, dict(rec(-.14, -.06, 26), cad=(0, -.10, 0)), 'd', .12)], [(1.52, dict(rec(0, .30), cad=(0, -.16, .06), cadg=(34, 0, 0), pec=(16, 0, 0), cab=(-30, 0, 0), c='susto'), 's', .16), (1.66, dict(pD=pie(.12, .92, 0, arco=.10)), 's', .13), (1.80, dict(pI=pie(-.12, 1.42, 0, arco=.10), raiz=(0, 0, 1.15)), 's', .2), (1.94, dict(rec(0, zc), cad=(0, -.24, 0), cadg=(26, 0, 0), pec=(20, 0, 0), cab=(14, 0, 0), mD=mano((.16, .66, .40), 'raiz', (-.8, 0, .7), (-.6, 0, -.6), 'abierta'), mI=mano((-.16, .66, .40), 'raiz', (.8, 0, .7), (.6, 0, -.6), 'abierta')), 's', .14), (2.6, dict(c='duda', cab=(-8, 0, 0))), (3.15, dict(cab=(-44, 0, 0), c='susto'), 's', .2), (3.98, dict(rec(0, zc - .25), cab=(-30, 0, 0)), 's', .4)])
    return dict(D=D, K=K, R=[R], hit=[[toque(a, (0, -30, -14), (0, -22, 0))]], est=[(1.18, 1.50, 'C', 0), (1.86, 2.18, 'C', 1)], fx=lambda t, C: une(marca('danio', t, t0, a, (0, D), .9), marca('danio', t, a + .02, b, (0, D), .9), estalla(0, t, a, (-.02, .98, D - .16), 1.0, piso=False), palabra_('FxClanc', t, a + .01, (-.2, 1.72, D), .95, .45), palabra_('FxZum', t, b - .06, (.0, 1.90, D - .3), 1.0, .5), palabra_('FxEpa', t, 2.5, (-.05, 2.12, .1), 1.0, .6), sudor(t, 3.2, 3.9, 'I')))

# ============================================================================== 3. rompehuesos: la mordida
@atq('Rompehuesos', 3, (4,))
def _(IM):
    h = IM[0]; D = 1.30; t0 = desde('Rompehuesos'); BR = lambda: mano((-.015, 1.300, .330), 'o:Cabeza', (-1, .05, .25), (0, -1, 0), 'abierta', codo=(1, 0, -.2))
    CE = dict(mD=mano((.32, .86, .30), 'raiz', (.3, .2, 1), (0, -1, 0), 'garra', codo=(1, 0, -.4)), mI=mano((-.32, .86, .30), 'raiz', (-.3, .2, 1), (0, -1, 0), 'agarra', codo=(-1, 0, -.4)))
    K = une_k([(0, dict(c='serio')), (.45, dict(c='astuto', comis=(1, 1), lengua=.8, boca=10)), (.62, dict(cab=(4, 0, 10))), (.85, dict(lengua=0, boca=0, c='furia', cresta=.8)), (1.06, dict(hi(0, -.12), cad=(0, -.13, -.10), cadg=(26, 0, 0), pec=(10, 0, 0), cab=(-14, 0, 0), boca=44, tw=0, **CE), 's', .30), (1.25, dict(boca=48)), (h - .01, dict(hi(0, .16), cad=(0, -.03, .16), cadg=(26, 0, 0), pec=(18, 0, 0), cab=(6, 0, 0)), 'A', .17), (h, dict(boca=9), 'a', .05), (h, dict(c='esfuerzo'))],
              [(h + .14, dict(cab=(10, -26, 14), tw=16), 's', .12), (h + .30, dict(cab=(10, 28, -14), tw=-16), 's', .14), (h + .46, dict(cab=(10, -26, 14), tw=16), 's', .14), (h + .62, dict(cab=(12, 14, -6), tw=-8), 's', .14), (h + .78, dict(cab=(-12, 0, 0), boca=30, cad=(0, -.04, -.04), cadg=(6, 0, 0), pec=(6, 0, 0), tw=0), 'd', .12)],
              # se le quedó la paja en los dientes: la escupe
              [(2.28, dict(hi(0, 0), c='asco', boca=6, cab=(10, 0, 8)), 's', .2), (2.46, dict(cach=(1.2, 1.2), boca=0)), (2.60, dict(boca=14, lengua=.7, cab=(20, 0, 0), cach=(.9, .9)), 'a', .08), (2.76, dict(boca=0, lengua=0, cab=(4, 0, 0))), (2.86, dict(boca=14, lengua=.7, cab=(20, 0, 0)), 'a', .08), (3.0, dict(boca=0, lengua=0)), (3.2, dict(c='astuto', comis=(.9, .3), cresta=0))], VUELVE(3.7, .36, c='serio', comis=(.4, .4)), SE_TAPA(1.15), NADA_P(2.3))
    R = une_k(QUIEN(), [(.6, dict(c='duda')), (1.0, dict(c='susto', cab=(-10, 0, 0))), (1.18, dict(mD=mano((.10, .98, .52), 'raiz', (0, .4, 1), (0, 0, 1), 'plana')), 's', .2), (h, dict(c='ay', mD=BR()), 'l', .05), (h + .14, dict(tw=24, cad=(-.05, -.05, .04))), (h + .30, dict(tw=-24, cad=(.05, -.05, .04))), (h + .46, dict(tw=24, cad=(-.05, -.05, .04))), (h + .62, dict(tw=-10)), (h + .80, dict(rec(0, -.34), mD=mano((.12, .86, .22), 'raiz', (-.6, .6, .3), (0, 0, -1), 'floja'), mI=mano((-.04, .84, .26), 'raiz', (.8, .3, 0), (0, 0, -1), 'plana'), cad=(0, -.08, -.02), tw=0), 'd', .18), (2.5, dict(cab=(20, 14, 0), c='mareo')), (3.4, dict(cab=(6, 0, 0), c='duda'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-14, 0, 0), (-8, 0, 0))]], fx=lambda t, C: une(marca('marcado', t, t0, h, (0, D), .9), estalla(2, t, h, (-.02, 1.14, .74), 1.0, 'marcado', piso=False), palabra_('FxCrac', t, h + .01, (.0, 2.05, .5), 1.05, .7), marcado(t, h + .5, 3.95), {k: v for k, v in golpe(5, t, 2.58, (0, 1.05, .75), .4).items()}))

# ============================================================================== 4. pintura en la cara: ciega
DESDE_LATA = lambda C: boquilla(C)
@atq('Pintura_en_la_cara', 3, (4,))
def _(IM):
    h = IM[0]; D = 1.95; t0 = desde('Pintura_en_la_cara'); c = bolita('Pintura_en_la_cara'); ob = (0, 1.10, D - .18)
    K = une_k([(0, dict(c='serio')), (.28, dict(c='astuto', comis=(.9, .3)))], agita_(c, 'morado'), [apunta((0, 1.10, D), h - .03, .16), (h - .10, dict(hi(0, .10), cad=(0, -.08, .02), cadg=(14, 0, 0), tw=-22, c='concentra', lengua=.7, boca=6), 's', .2), (h + .55, dict(boca=0, lengua=0, tw=-14))], *[[(h + .09*i, {'mI': apunta((.12*(-1)**i, 1.12 + .08*(i % 3 - 1), D), 0)[1]['mI']}, 's', .08)] for i in range(1, 6)],
              # mira el cuadro con ojo de artista... le falta un puntito
              [(2.05, dict(hi(0, -.04), mI=mano((-.150, 1.200, .420), 'raiz', (.2, .9, .3), (.6, 0, -.8), 'agarra', codo=(-1, -.3, -.1)), mD=mano((.170, 1.270, .420), 'raiz', (-.1, 1, .1), (-.2, 0, -1), 'pulgar', codo=(1, -.3, -.1)), cab=(0, 0, 16), c='aburrido', parp=(0, 1), tw=0, cad=(0, -.04, -.03)), 's', .32), (2.55, dict(cab=(0, 0, -14))), (2.75, dict(parp=(0, 0), c='alerta')), apunta((.03, 1.02, D), 2.92, .16), (3.10, dict(c='feliz', comis=(1, 1), cab=(2, 0, 0)))], VUELVE(3.70, .34, c='serio', comis=(.4, .4), tinta=0), pelu((h, dict(pfel=1, ala=(.8, .8))), (1.9, dict(pfel=0, ala=(0, 0))), (2.1, dict(pcab=(0, 0, 16))), (2.6, dict(pcab=(0, 0, -14))), (3.1, dict(pcab=(0, 0, 0), pfel=1)), (3.8, dict(pfel=0))))
    R = une_k(QUIEN(), [(.9, dict(c='duda', cab=(0, 0, 10))), (1.2, dict(c='susto', cab=(-8, 0, 0)))], AY(h, -.12), a_ciegas(1.95, 3.98, 0, -.12))
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-28, 0, 0), (-12, 0, 0))]], fx=lambda t, C: une(agita(t, c, C, 'morado'), cuna('cegado', t, t0, h, (0, .35), 3.0), chorro(t, h - .06, h + .50, C, lambda t: (.10*math.sin(t*30), 1.10 + .06*math.cos(t*23), D - .16), 'morado', 1.1), chorro(t, 2.92, 3.04, C, (.03, 1.02, D - .28), 'morado', .4), palabra_('FxPsss', t, h, (-.05, 1.72, 1.1), 1.1, .7), mancha_cara(t, h + .05), golpe(1, t, h + .02, ob, .9, e='cegado'), cegado(t, h + .45, 3.95)))

# ============================================================================== 5. firma pegajosa: el piso frena
@atq('Firma_pegajosa', 4, (4,))
def _(IM):
    h = IM[0]; D = 2.35; r = 1.6; t0 = desde('Firma_pegajosa'); c = (.06, .34, .60); fin = 4.9
    tr = lambda t: (lambda u: (.75*math.cos(u*13) - .25 + .5*u, .02, D + .62*math.sin(u*11)))(lim((t - .82)/(h - .82)))
    K = une_k([(0, dict(c='astuto', comis=(.8, .4)))], agita_(c, 'amarillo', antes=.12), [(.80, dict(hi(0, .02), cad=(0, -.10, 0), cadg=(22, 0, 0), pec=(14, 0, 0), cab=(16, 0, 0), mira=(0, -12), c='concentra', lengua=.7, boca=5), 's', .22)], *[[(.80 + .08*i, {'mI': apunta((tr(.80 + .08*i)[0], .0, D - .4), 0, des=(-.30, .92, .32))[1]['mI']}, 's', .08)] for i in range(8)], [(h + .04, dict(mI=mano((-.460, 1.180, .220), 'raiz', (-.5, .8, .1), (.8, .3, 0), 'agarra', codo=(-1, -.2, -.3)), cad=(0, -.03, -.02), cadg=(6, 0, 0), pec=(4, 0, 0), cab=(6, 0, 0), c='orgullo', comis=(.9, .9), lengua=0, boca=0, mira=(0, -8)), 'd', .16)],
              # cada paso que él da, ella lo celebra
              [(1.95, dict(c='feliz', comis=(1, 1), mira=(0, 0)))], risa_(2.1, .9, 20), [(3.05, dict(hi(-.10, 0, 0), cab=(0, 0, 12), c='tierno', comis=(.6, .6), mD=mano((.190, .980, .330), 'raiz', (-.5, .8, .2), (-.3, 0, -1), 'plana', codo=(.9, -.6, -.2))), 's', .3), (3.4, dict(cab=(6, 0, 12))), (3.9, dict(c='astuto', comis=(.9, .3), cab=(0, 0, -8)))], VUELVE(4.85, .4, c='serio', comis=(.4, .4), tinta=0), SE_RIE(2.1, .9), ALETEA(h, .4))
    R = une_k(QUIEN(), [(.9, dict(c='duda', cab=(22, 0, 0))), (h, dict(c='susto', cab=(24, 0, 0), cad=(0, -.05, 0)))], [(1.70, dict(cab=(4, 0, 0), c='bravo'))], lento(1.75, 4.3, 0, .46), [(2.4, dict(c='susto')), (3.4, dict(c='bravo')), (4.4, dict(c='duda', cab=(20, 0, 0))), (4.95, dict(cab=(0, 0, 0)))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (6, 0, 0), (4, 0, 0))]], fx=lambda t, C: une(agita(t, c, C, 'amarillo'), marca('frenado', t, t0, h, (0, D), r), firma(t, .80, h, (0, D), r*(1 - .0*t)*(1 - sube(t, fin, fin + .3))) if t < fin + .3 else {}, chorro(t, .78, h, C, tr, 'amarillo', .8, s=1.1), palabra_('FxPsss2', t, .85, (-.35, 1.85, .4), 1.0, .5), onda('frenado', t, h, 0, D, 1.8), pegado(t, h + .1, 4.6, C), frenado(t, h + .25, h + 2.6), corazones_(t, 3.2, (0, 1.95, .1), 1.2)))

# ============================================================================== 6. raya caliente: quema
@atq('Raya_caliente', 3, (4,))
def _(IM):
    h = IM[0]; D = 2.75; t0 = desde('Raya_caliente'); c = (.06, .36); A0, B0 = (0, .62), (0, 6.1); tr = lambda t: (.0, .02, .7 + 4.4*lim((t - .42)/.44))
    RASPA = [(1.02, (.90, 1.15, -.55), 's'), (1.16, (1.05, .60, -.10), 'a'), (1.22, (.86, .235, .20), 'l'), (h, (.02, .235, .66), 'l'), (h + .12, (-.70, .235, .62), 'l'), (h + .30, (-1.00, .55, .10), 'd')]
    K = une_k([(0, dict(c='serio')), (.2, dict(c='astuto', comis=(.8, .3)))], agita_(c, 'rojo', antes=.10), [(.44, dict(hi(0, 0), cad=(0, -.08, .02), cadg=(18, 0, 0), cab=(10, 0, 0), c='concentra'), 's', .16)], *[[(.44 + .11*i, {'mI': apunta((0, .02, tr(.44 + .11*i)[2] + .3), 0, des=(-.28, .95 + .03*i, .32))[1]['mI']}, 's', .10)] for i in range(5)],
              [(1.02, dict(mD=mano((.420, 1.120, -.080), 'raiz', (.5, .5, .3), (-1, 0, 0), 'puno', codo=(1, -.1, -.4)), mI=LATA_I, tw=36, cad=(0, -.05, -.03), cadg=(6, 0, 0), cab=(6, 0, 0), c='furia'), 's', .2), (h - .02, dict(mD=mano((.140, .640, .420), 'raiz', (-.3, -.5, .9), (-1, 0, 0), 'puno', codo=(.9, -.2, -.5)), tw=-10, cad=(0, -.13, .02), cadg=(24, 0, 0)), 'a', .22), (h + .16, dict(mD=mano((-.140, .720, .420), 'raiz', (-.9, -.2, .5), (-.4, 0, -1), 'puno', codo=(.8, -.4, -.2)), tw=-34), 'd', .18), (h, dict(boca=26, grun=1), 'd', .06), (h + .3, dict(boca=0, grun=0))], manda(RASPA, 1.0, h + .32, [(1.02, 1.05, 's', .2), (h + .3, 1.3), (h + .8, .55, 's', .4)]),
              # se calienta las manos en la fogata que hizo
              VUELVE(2.05, .34, c='feliz', comis=(1, 1)), [(2.45, dict(hi(0, -.10), mD=mano((.150, .900, .430), 'raiz', (0, .5, 1), (0, -.6, 1), 'abierta', codo=(.9, -.5, -.3)), c='sereno', comis=(.8, .8), cab=(4, 0, 6)), 's', .32), (3.05, dict(cab=(4, 0, -6)))], VUELVE(3.75, .32, c='serio', comis=(.4, .4), tinta=0), SE_TAPA(1.2), NADA_P(1.9), pelu((2.4, dict(ala=(.7, .7), pfel=1)), (3.5, dict(ala=(0, 0), pfel=0))))
    q = h + .12
    R = une_k(QUIEN(), [(.75, dict(c='duda', cab=(24, 0, 0))), (1.25, dict(c='susto'))], [(q, dict(c='ay')), (q + .15, dict(raiz=(-.55, .40, -.05), gir=(0, 50, 0), pD=pata((.16, .30, .16), (.1, -.2, 1), (0, -1, 0)), pI=pata((-.16, .34, .10), (-.1, -.2, 1), (0, -1, 0)), mD=mano((.36, 1.16, .10), 'raiz', (.3, 1, 0), (0, 0, 1), 'abierta'), mI=mano((-.36, 1.16, .10), 'raiz', (-.3, 1, 0), (0, 0, 1), 'abierta')), 'd', .15), (q + .34, dict(rec(-1.05, -.02, 90), cad=(0, -.10, 0)), 'a', .17)], *[[(q + .56 + .26*i, dict(rec(-1.05 + (.22, -.16, .18, -.12, .08, 0)[i], (.14, -.14, .10, -.08, .06, 0)[i], (150, 20, 160, 30, 120, 70)[i]), c='susto' if i % 2 else 'ay', cad=(0, -.03 - .05*(i % 2), 0)), 's', .23)] for i in range(6)], [(q + .5, dict(mD=mano((.17, .56, -.20), 'raiz', (-.3, -.9, -.2), (0, 0, 1), 'abierta', codo=(1, -.2, -.6)), mI=mano((-.17, .56, -.20), 'raiz', (.3, -.9, -.2), (0, 0, 1), 'abierta', codo=(-1, -.2, -.6))), 's', .2)], [(3.6, dict(rec(-1.0, 0, 40), c='mareo', **{k: v for k, v in FIRME.items()}), 's', .3)])
    return dict(D=D, K=K, R=[R], hit=[[toque(q, (-16, 0, 10), (-8, 0, 0))]], fx=lambda t, C: une(agita(t, c, C, 'rojo'), franja('quemado', t, .42, h, A0, B0, .9), linea(t, .42, .90, h, A0, B0, 3.5), chorro(t, .42, .90, C, tr, 'rojo', .6), chispas(t, [(1.22, h + .12)], C, lambda C: C[0].pos['Candado'] + V(0, -.18, 0), 10, 1.2), palabra_('FxFuaa', t, h + .03, (-.1, 1.95, 1.5), 1.1, .7), golpe(2, t, q, (0, .55, D - .1), .9, e='quemado'), quemado(t, q + .05, 3.5)))

# ============================================================================== 7. te saca a pasear: arrastra
def monta(yaw=-62, x=0.0, z=0.0, y=0.0): """De lado sobre la patineta, que va hacia donde diga raiz."""; return dict(pD=pie(.150, .02, 14, 0, ALTO_T + .004, en='raiz'), pI=pie(-.155, -.03, -12, 0, ALTO_T + .004, en='raiz'), tabla=lugar('raiz', (0, ALTO_T, 0), (0, -yaw, 0)))
@atq('Paseo', 4, (4,))
def _(IM):
    h = IM[0]; D = 2.9; t0 = desde('Paseo'); x1 = -.62; za, zf = (4.9, 5.4) if JUEGO else (8.7, 9.6)          # en el juego lo lleva seis bloques
    zt = lambda t: k1(t, (h + .22, 0), (h + .60, 1.3, 'a'), (3.05, za, 'l'), (3.55, zf, 'd')); xt = lambda t: x1*sube(zt(t), .2, 2.4)
    P = gira_candado(.35, 1.05, .52, 2.5, (.10, 1.95, .05), u=(1, 0, 0), v=(0, 0, 1), f0=.1) + [(1.14, (.35, 1.75, -.55), 's')]
    K = une_k([(0, dict(c='serio')), (.10, dict(tabla=None)), (.34, dict(tabla=tabla(-.03, .10, 0), c='astuto', comis=(.9, .4)), 's', .28), (.36, dict(mD=mano((.240, 1.420, .060), 'raiz', (0, 1, .1), (-1, 0, 0), 'puno', codo=(1, .1, -.2))), 's', .24), (.55, dict(pI=pie(-.03, .20, -10, 0, ALTO_T + .004, arco=.10)), 's', .18), (.9, dict(c='concentra')), (1.12, dict(mD=mano((.330, 1.420, -.140), 'raiz', (0, .8, -.3), (-1, 0, 0), 'puno', codo=(1, .2, -.2)), tw=34), 's', .16), (h - .03, dict(mD=mano((.120, 1.100, .560), 'raiz', (-.1, .1, 1), (-1, 0, 0), 'puno', codo=(.9, -.3, -.3)), tw=-20), 'a', .17), (h + .05, dict(c='feliz', comis=(1, 1)))],
              [(.34, dict(candado=None)), (.346, dict(libre=1), 'p', .003), (.35, dict(libre=0, candado=lambda c: (c.espacio('raiz')[1](ks(c.q_t, *P)), I3, 1.0)), 'p', .003), (1.145, dict(candado=lugar('o:Cadera', (0, .62, .17))), 'a', .18), (.36, dict(largo=.60), 's', .2), (1.14, dict(largo=1.1)), (h, dict(largo=2.6), 'l', .15), (h + .02, dict(tensa=0)), (2.3, dict(largo=2.2)), (3.0, dict(largo=2.1)), (3.62, dict(libre=0)), (3.625, dict(libre=1), 'p', .003), (4.15, dict(largo=.55), 's', .45)],
              # se sube y sale patinando, con él detrás
              [(h + .06, dict(pD=pie(.20, -.10, 18))), (h + .20, dict(raiz=(0, 0, 0), gir=(0, 0, 0)), 'l'), (h + .24, dict(monta(-62), gir=(0, -62, 0), cad=(0, -.10, 0), cadg=(10, 0, 0), pec=(8, 0, 0), cin=(4, 0, 0), tw=6, cab=(0, 0, 0)), 's', .24), (h + .40, dict(cab=(0, 40, 0), viento=1.4, c='ilusion', boca=20, comis=(1, 1), lengua=.6), 's', .2), (h + .3, dict(mD=mano((.340, .920, -.240), 'raiz', (.3, 0, -1), (-1, 0, 0), 'puno', codo=(1, -.2, -.4)), mI=mano((-.420, 1.140, .160), 'raiz', (-.8, .4, .3), (.2, 0, 1), 'agarra', codo=(-1, 0, -.3))), 's', .24), (2.3, dict(cab=(0, -110, 0), c='feliz', boca=26), 's', .24), (2.95, dict(cab=(0, 30, 0), c='alerta', boca=0, lengua=0), 's', .2)],
              # frena de lado; él sigue de largo
              [(3.10, dict(gir=(0, -62, 0))), (3.30, dict(gir=(0, -150, 0), cad=(0, -.16, 0), cadg=(4, 0, -16), viento=0, c='esfuerzo'), 's', .2), (3.62, dict(cadg=(4, 0, 0), cad=(0, -.06, 0), c='orgullo', comis=(1, .6), cab=(0, 60, 0)), 's', .25)], [(4.05, dict(gir=(0, -150, 0))), (4.42, dict(hi(x1, zf, 0), tabla=tabla(x1 - .05, zf + .05, 100)), 's', .34), (4.62, dict(tabla=None), 's', .30)], VUELVE(4.80, .3, x1, zf, c='serio', comis=(.4, .4)), pelu((h + .2, dict(ala=(1.1, 1.1), pceja=-1), 's', .1), (1.9, dict(vuelo=.6, pfel=1, ala=(0, 0))), (3.2, dict(vuelo=0)), (3.4, dict(pcab=(0, 0, 0), pfel=0, pceja=0))))
    def ex(t, q):          # la ruta manda sobre la raíz
        if t < h + .22: return {}
        z = zt(t); x = xt(t); o = dict(raiz=(x, .0, z))
        if t > 4.05: return o
        return o
    zr = lambda t: max(D, k1(t, (h, D), (h + .62, D), (3.05, za - 2.0, 'l'), (3.62, zf + .9, 'd'))) if t > h else D
    def xr(t, q):
        if t < 1.75: return {}
        z = zr(t); return dict(raiz=(-(x1*.8)*sube(z, D, D + 1.6)*(1 - 1.7*sube(t, 2.95, 3.35)), q['raiz'][1], -(z - D)))
    ARR = dict(mD=mano((.40, 1.10, .20), 'raiz', (.5, .8, .3), (0, 0, 1), 'abierta'), mI=mano((-.40, 1.10, .20), 'raiz', (-.5, .8, .3), (0, 0, 1), 'abierta'), pD=pata((.18, .12, .52), (.1, .5, 1), (0, -1, .3)), pI=pata((-.16, .16, .50), (-.1, .5, 1), (0, -1, .3)))
    R = une_k(QUIEN(), [(.7, dict(c='duda', cab=(-10, 0, 0))), (1.2, dict(c='susto'))], [(h, dict(c='ay', cad=(0, -.05, -.06))), (1.6, dict(c='susto', cab=(-6, 40, 0), mD=mano((.16, .74, .30), 'raiz', (-.7, -.2, .6), (0, 0, -1), 'puno'), mI=mano((-.16, .74, .30), 'raiz', (.7, -.2, .6), (0, 0, -1), 'puno')), 's', .2), (h + .66, dict(raiz=(0, 0, 0)), 'l'), (h + .84, dict(raiz=(0, -.40, 0), gir=(-34, 0, 0), cadg=(0, 0, 0), cab=(20, 0, 0), c='ay', **ARR), 'a', .18), (h + .85, dict(cae=1, bota=.02), 'l', .02)], *[[(2.3 + .14*i, dict(bota=.10 if i % 2 == 0 else .0, gir=(-34 + 6*(-1)**i, 10*(-1)**i, 8*(-1)**i)), 's', .13)] for i in range(6)], [(3.62, dict(c='mareo', bota=0, gir=(-30, -40, 0)), 's', .3), (4.4, dict(cab=(10, 20, 10)))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (14, 0, 0), (12, 0, 0), cad=(0, -.04, -.04))]], extra=ex, extraR=[xr], base=dict(tinta=0), fx=lambda t, C: une(franja('arrastrado', t, t0, h, (0, .4), (0, 5.4), .62), golpe(1, t, h, (0, .70, D - .2), 1.0, e='arrastrado'), palabra_('FxClic', t, h, (0, 1.55, D), .0), palabra_('FxVamos', t, h + .28, (C[0].pos['Cabeza'][0], 2.05, C[0].pos['Cabeza'][2]), 1.15, .7), {k: v for i, (a, b) in enumerate(((2.02, 4.9), (3.12, 4.9))) for k, v in huella(i, t, a, b, C, 'riv' if i == 0 else 'tab').items()}, mareado(t, 3.75, 5.2, p=(0, 1.36, 0))))
def huella(i, t, a, b, C, de):
    """Rayas negras en el piso por donde va quedando el arrastre."""
    d = C[0].__dict__.setdefault('_hu', {}); p = C[1].pos['Cadera'] if de == 'riv' else C[0].pos['Tabla']
    if t < a or a > t: d.pop(i, None); return {}
    if i not in d: d[i] = [p.copy(), p.copy()]
    if t < a + (1.55 if de == 'riv' else .42): d[i][1] = p.copy()
    q = d[i][1] - d[i][0]; L = max(.05, float(math.hypot(q[0], q[2]))); k = 1 - sube(t, b - .4, b); return {} if k < .02 else {f'FxHuella{i}': dict(p=((d[i][0] + d[i][1])/2*V(1, 0, 1)), g=(0, math.degrees(math.atan2(q[0], q[2])), 0), s=(k*1.2, 1, L))}

# ============================================================================== 8. candado al tobillo: amarra
@atq('Candado_al_tobillo', 3, (4,))
def _(IM):
    h = IM[0]; D = 2.8; t0 = desde('Candado_al_tobillo'); f2 = h + 1.25
    P = gira_candado(.10, .98, .46, 3, (.42, .72, .10), f0=.5) + [(1.10, (.70, .60, -.75), 's'), (1.22, (.55, .245, .70), 'l'), (h, (.10, .245, D - .18), 'l')]
    K = une_k([(0, dict(c='astuto', comis=(.8, .3), largo=.52)), (.12, dict(mD=mano((.360, .840, .100), 'raiz', (.1, 0, 1), (-1, 0, 0), 'puno', codo=(.9, -.3, -.5))), 's', .2), (.7, dict(c='concentra')), (1.08, dict(hi(0, -.04), mD=mano((.400, .620, -.160), 'raiz', (.2, -.4, -.8), (-1, 0, 0), 'puno', codo=(1, 0, -.6)), tw=30, cad=(.02, -.15, -.04), cadg=(26, 0, 0), pec=(12, 0, 0), cab=(-6, 0, 0)), 's', .24), (h - .06, dict(mD=mano((.140, .520, .560), 'raiz', (-.1, -.2, 1), (-1, 0, 0), 'puno', codo=(.9, -.2, -.5)), tw=-18, cad=(0, -.17, .06), cadg=(30, 0, 0)), 'a', .20), (h + .05, dict(c='feliz', comis=(1, 1)))], manda(P, .10, h, [], suelta=False), [(h + .001, dict(candado=lugar('o:PieD', (.10, .20, .09))), 'p', .002), (1.10, dict(largo=.95), 's', .2), (h, dict(largo=2.75), 'l', .15), (f2, dict(libre=0)), (f2 + .004, dict(libre=1), 'p', .003), (f2 + .5, dict(largo=.52), 's', .45)],
              # tironea: salta para acá, salta para allá
              [(1.75, dict(hi(0, -.06), cad=(0, -.05, -.05), cadg=(4, 0, 0), pec=(4, 0, 0), tw=10, mD=mano((.260, .900, .340), 'raiz', (-.1, .4, 1), (-1, 0, 0), 'puno', codo=(.9, -.4, -.4)), cab=(2, 0, 0)), 's', .3), (2.0, dict(mD=mano((.330, 1.060, .120), 'raiz', (-.1, .6, .8), (-1, 0, 0), 'puno', codo=(1, -.2, -.6)), tw=26, cad=(0, -.06, -.09)), 'a', .12), (2.2, dict(mD=mano((.260, .900, .340), 'raiz', (-.1, .4, 1), (-1, 0, 0), 'puno', codo=(.9, -.4, -.4)), tw=8)), (2.36, dict(mD=mano((.330, 1.060, .120), 'raiz', (-.1, .6, .8), (-1, 0, 0), 'puno', codo=(1, -.2, -.6)), tw=26), 'a', .12)], risa_(1.9, .7, 18), VUELVE(3.05, .36, c='astuto', comis=(.9, .4)), [(3.8, dict(c='serio', comis=(.4, .4), cab=(4, 0, 0)))], pelu((1.8, dict(pcab=(16, 0, 0))), (3.0, dict(pcab=(0, 0, 0)))), SE_RIE(1.95, .8))
    PU = lambda: dict(mD=mano((.02, .96, .52), 'raiz', (0, 0, 1), (-1, 0, 0), 'puno'), tw=50)
    JU = lambda t, z, h_=.16, w=0: [(t, dict(raiz=(w, h_, z - .02), cad=(0, .01, 0)), 'd', .13), (t + .15, dict(raiz=(w, 0, z), cad=(0, -.10, 0)), 'a', .14)]
    JT = lambda z, w=0: dict(pD=pie(.075, .02, 6, en='raiz'), pI=pie(-.075, -.01, -6, en='raiz'))
    R = une_k(QUIEN(), [(1.05, dict(c='duda', cab=(18, 0, 0)))], [(h, dict(c='ay')), (h + .06, dict(JT(0), cad=(0, -.09, 0), cadg=(10, 0, 0), mD=mano((.34, .92, .20), 'raiz', (.6, .3, .7), (0, -1, 0), 'abierta'), mI=mano((-.34, .92, .20), 'raiz', (-.6, .3, .7), (0, -1, 0), 'abierta'), cab=(24, 0, 0)), 's', .08), (1.62, dict(cab=(-4, 0, 0), c='bravo'))], JU(1.72, .10), [(1.93, dict(tw=-16, mD=mano((.18, .90, .02), 'raiz', (0, .3, 1), (-1, 0, 0), 'puno'))), (2.04, dict(PU(), cadg=(16, 0, 0)), 'a', .10), (2.20, dict(tw=0, mD=Q.GUARDIA['mD'], cadg=(4, 0, 0)))], JU(2.10, .24), JU(2.44, .40), [(f2 + .02, dict(c='duda')), (f2 + .30, dict(rec(0, .34), **FIRME), 's', .28), (3.2, dict(c='bravo'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (18, 0, 0), (10, 0, 0), cad=(0, -.05, 0))]], est=[(1.12, h, 'C', 0)], fx=lambda t, C: une(franja('enredado', t, t0, h, (0, .4), (0, 6.2), .62), amarrado(t, h, f2, C), golpe(1, t, h, (0, .20, D - .2), 1.0, e='enredado'), onda('enredado', t, h, 0, D, .9), palabra_('FxClic', t, h + .02, (.0, 1.75, D), 1.1, .7), chispas(t, [(1.20, h)], C, lambda C: C[0].pos['Candado'] + V(0, -.18, 0), 6, .9), {k: v for k, v in golpe(3, t, f2, (0, .15, D - .45), .6).items()}))

PARADA = lugar('raiz', (.390, .352, .200), (-90, 0, 0))          # parada de cola, para apoyarse
# ============================================================================== 9. palanca: la única que eleva
@atq('Palanca', 3, (4, 7))
def _(IM):
    h, ca = IM; D = 1.28; t0 = desde('Palanca'); zc = .70
    K = une_k([(0, dict(c='serio')), (.08, dict(tabla=None)), (.36, dict(tabla=tabla(.02, .42, 0)), 's', .30), (.30, dict(c='astuto', comis=(1, .5), cab=(16, 0, 0), mira=(0, -10))), (.55, dict(pD=pie(.06, .20, 6, 0, ALTO_T + .004, arco=.10)), 's', .18), (.78, dict(tabla=tabla(.02, zc, 0), cab=(6, 0, 0), mira=(0, 0)), 's', .22), (.86, dict(pD=pie(.10, -.02, 14, arco=.05)), 's', .2), (1.0, dict(cad=(0, -.15, -.02), cadg=(20, 0, 0), pec=(10, 0, 0), c='concentra', raiz=(0, 0, 0)), 's', .22), (1.18, dict(raiz=(0, .52, .16), cad=(0, 0, 0), cadg=(4, 0, 0), pec=(2, 0, 0), pD=pata((.12, .34, .06), (0, -.4, 1), (0, -1, -.3)), pI=pata((-.12, .40, .02), (0, -.4, 1), (0, -1, -.3)), mD=mano((.420, 1.260, .060), 'raiz', (.6, .7, 0), (0, 0, 1), 'puno', codo=(1, 0, -.3)), mI=mano((-.420, 1.260, .060), 'raiz', (-.6, .7, 0), (0, 0, 1), 'agarra', codo=(-1, 0, -.3)), c='ilusion', boca=20), 'd', .18), (h, dict(raiz=(0, 0, .20), pD=pie(.075, zc - .30, 8, 0, .030), pI=pie(-.075, zc - .33, -8, 0, .030), cad=(0, -.16, 0), cadg=(18, 0, 0)), 'a', .14), (h - .004, dict(tabla=tabla(.02, zc, 0)), 'l'), (h + .05, dict(tabla=tabla(.02, zc - .02, 0, .10, 42)), 'D', .05), (h + .02, dict(c='esfuerzo', boca=0, grun=.6))],
              # la tabla salta, la ataja sin mirar y lo ve subir
              [(h + .12, dict(tabla=tabla(.02, zc - .02, 0, .10, 42)), 'l'), (1.74, dict(tabla=PARADA), 's', .26), (1.70, dict(hi(0, 0), cad=(0, -.03, -.02), cadg=(4, 0, 0), pec=(2, 0, 0), mD=mano((.395, .735, .200), 'raiz', (.2, -.4, 1), (0, -1, 0), 'agarra', codo=(1, 0, -.5)), mI=LATA_I), 's', .24), (1.66, dict(c='alerta', cab=(-40, 0, 0), mira=(0, 14), comis=(.8, .8)), 's', .2), (ca - .02, dict(cab=(20, 0, 0), mira=(0, -12)), 'a', .24), (ca + .08, dict(c='dolor', comis=(0, 0))), (ca + .45, dict(c='riepena', comis=(1, 1), cab=(6, 10, 6), mira=(0, 0)))], risa_(ca + .5, .5, 14), [(3.20, dict(tabla=PARADA)), (3.55, dict(tabla=None), 's', .32)], VUELVE(3.75, .34, c='serio', comis=(.4, .4)), SE_TAPA(1.02), NADA_P(1.5), pelu((1.75, dict(pcab=(-40, 0, 0))), (ca, dict(pcab=(20, 0, 0)), 'a', .2), (ca + .4, dict(pcab=(0, 0, 0)))))
    R = une_k(QUIEN(), [(.75, dict(c='duda', cab=(26, 0, 0))), (1.1, dict(c='duda', cab=(-20, 0, 0)))], [(h, dict(c='susto', raiz=(0, 0, 0)), 'l'), (h + .06, dict(AIRE, raiz=(0, .30, -.04), cab=(-20, 0, 0)), 'l', .06), (h + .50, dict(raiz=(0, 1.95, -.30), gir=(-70, 0, 0), flojo=.3), 'd', .44), (h + .62, dict(raiz=(0, 1.93, -.34), gir=(-130, 20, 0)), 'l', .12), (ca - .02, dict(raiz=(0, .05, -.46), gir=(-290, 30, 0), flojo=1, cae=0), 'a', .36), (ca, dict(raiz=(0, -.42, -.46), gir=(-450, 30, 0), cae=1, bota=0, c='ay'), 'l', .03), (ca + .12, dict(bota=.13), 'd', .12), (ca + .26, dict(bota=0), 'a', .14), (ca + .4, dict(BOCARRIBA, c='ko'), 's', .3)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-20, 0, 0), (-10, 0, 0))]], fx=lambda t, C: une(marca('elevado', t, t0, h, (0, D), .9), estalla(3, t, h, (0, .30, D - .10), 1.2, 'elevado', piso=False), onda('elevado', t, h, 0, D - .1, 1.2), palabra_('FxToc', t, h + .02, (-.40, 1.70, .5), 1.1, .65), elevado(t, h + .06, ca - .05, C), onda('danio', t, ca, 0, D + .4, 1.1), estalla(1, t, ca, (0, .20, D + .4), .9, piso=False), mareado(t, ca + .5, 3.95, p=(0, 1.12, .28), r=.18)))

# ============================================================================== 10. patineta suelta: derriba
@atq('Patineta_suelta', 4, (4, 8))
def _(IM):
    h, r2 = IM; D = 3.1; t0 = desde('Patineta_suelta'); zl = D + .95
    TB_ = lambda t: k1(t, (.95, .42), (h, D - .10, 'a'), (1.85, 6.9, 'd'), (2.05, 6.7, 's'), (r2, zl + .28, 'a'), (r2 + .02, zl + .28), (3.30, .40, 'd'))
    def tab(c):
        t = c.q_t; z = TB_(t); y = 0.0; p = 0.0; yaw = 0.0
        if h - .02 < t < h + .22: u = (t - h + .02)/.24; y = .10*math.sin(math.pi*u); p = 20*math.sin(math.pi*u)
        if 1.85 < t < 2.05: yaw = 180*suave((t - 1.85)/.2)
        elif t >= 2.05: yaw = 180
        if r2 <= t < r2 + .36: u = (t - r2)/.36; y = .62*math.sin(math.pi*u); p = -40*math.sin(TAU*u)
        return V(0, ALTO_T + y, z), giro(-p, yaw, 0), 1.0
    K = une_k([(0, dict(c='serio')), (.08, dict(tabla=None)), (.36, dict(tabla=tabla(.0, .42, 0)), 's', .30), (.30, dict(c='astuto', comis=(1, .4))), (.58, dict(pD=pie(.03, .34, 4, 0, ALTO_T + .004, arco=.10)), 's', .20), (.76, dict(pD=pie(.03, .28, 4, 0, ALTO_T + .004))), (.945, dict(tabla=tabla(.0, .42, 0)), 'l'), (.95, dict(tabla=tab), 'p', .004), (.92, dict(cad=(0, -.08, -.03), cadg=(8, 0, 0)), 's', .2), (1.06, dict(pD=pata((.06, .20, .62), (0, .2, 1), (0, -1, .1)), cadg=(-4, 0, 0), cad=(0, -.04, .02), c='esfuerzo'), 'a', .13), (h + .02, dict(hi(0, .02), cad=(0, -.045, -.03), cadg=(8, 0, 0)), 's', .22), (h + .1, dict(c='feliz', comis=(1, 1), cab=(-4, 0, 0)))], risa_(h + .15, .7, 22),
              # y vuelve sola
              [(2.2, dict(c='alerta', cab=(0, 0, 0))), (2.45, dict(mD=mano((.240, 1.120, .420), 'raiz', (0, 1, .3), (0, 0, 1), 'plana', codo=(1, -.4, -.2)), c='astuto', comis=(.9, .3)), 's', .24), (r2, dict(c='sorpresa', comis=(0, 0)), 's', .1), (r2 + .3, dict(c='astuto', comis=(1, 1), mD=SUELTA_D)), (3.12, dict(pD=pata((.08, .30, .42), (0, .5, 1), (0, -1, .5)), cad=(-.04, -.02, -.03)), 's', .2), (3.34, dict(pD=pie(.03, .36, 4, 0, ALTO_T + .004), cad=(0, -.05, 0)), 'a', .16), (3.60, dict(c='orgullo', comis=(1, .7), cab=(-6, 0, 6))), (4.10, dict(tabla=tab)), (4.12, dict(tabla=tabla(0, .40, 180)), 'p', .01), (4.44, dict(tabla=None, pD=pie(.175, -.085, 18, arco=.08)), 's', .30)], VUELVE(4.85, .34, c='serio', comis=(.4, .4)), SE_RIE(h + .2, .8))
    R = une_k(QUIEN(), [(1.12, dict(c='duda', cab=(16, 0, 0))), (h, dict(c='susto')), (h + .10, dict(pD=pata((.14, .52, .52), (0, .8, 1), (0, -.6, 1)), pI=pata((-.12, .60, .46), (0, .8, 1), (0, -.6, 1)), mD=mano((.44, 1.20, .02), 'raiz', (.6, .8, 0), (0, 0, 1), 'abierta'), mI=mano((-.44, 1.20, .02), 'raiz', (-.6, .8, 0), (0, 0, 1), 'abierta'), raiz=(0, .34, -.12), gir=(-50, 0, 0)), 'd', .10)], vuela(h + .11, -.12, .30, .10, .36, g0=(-50, 0, 0), y0=.34, resbala=.10, plato=False), [(r2, dict(c='ay')), (r2 + .5, dict(c='ko'))])
    return dict(D=D, K=K, R=[R], hit=[[toque(r2, (34, 0, 0), (16, 0, 0))]], fx=lambda t, C: une(franja('derribado', t, t0, h, (0, .5), (0, 7.0), .62), estalla(4, t, h, (0, .22, D - .05), 1.1, 'derribado', piso=False), palabra_('FxPaf', t, h + .32, (0, 1.50, D + .3), 1.15, .7), onda('derribado', t, h + .47, 0, D + .5, 1.2), franja('derribado', t, 2.10, r2, (0, 6.6), (0, zl), .62), estalla(5, t, r2, (0, .32, zl + .1), .9, piso=False), palabra_('FxClanc', t, r2 + .01, (0, 1.30, zl), .9, .5), mareado(t, 1.95, 5.2, p=(0, 1.12, .28), r=.18)))

# ------------------------------------------------------------------------------ armar
def _cintas(est, t):
    """Qué deja estela y cuándo: el candado (C), con el color de la cinta k."""
    P = dict(C=(('Candado', (0, -.02, 0)), ('Candado', (0, -.26, 0))), T=(('Tabla', (-.08, 0, -.30)), ('Tabla', (.08, 0, -.30)))); o = []
    for a, b, q, k in est:
        f = pulso(t, a, a + .04, b, b + .10)
        if f > .02: o.append(dict(k=k, a=P[q][0], b=P[q][1], dura=.13, f=f))
    return tuple(o)
def clips(solo=None):
    try: import punk_ataques2          # noqa: suma los otros a ATQ
    except ModuleNotFoundError: pass
    out = []
    for a in TB.ATAQUES:
        n = a['clip']
        if n not in ATQ or (solo and n not in solo): continue
        T, f = ATQ[n]; d = f(IMP[n]); hay = d.get('hay') or ((0, d['D'], 180),); est = d.get('est', ()); ex = d.get('extra'); X_ = (lambda t, q, est=est, ex=ex: dict((ex(t, q) if ex else None) or {}, estelas=_cintas(est, t))); pose = actuar(L, d['K'], X_, d.get('fx'), d.get('base'), pestañea=d.get('pest', ())); BR = d.get('baseR') or [None]*len(hay); XR = d.get('extraR') or [None]*len(hay)
        out.append(Clip(n, T, pose, [(actuar(Q, k, XR[i], None, BR[i], golpes=d['hit'][i]), g) for i, (k, g) in enumerate(zip(d['R'], hay))]))
    return out
