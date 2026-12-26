"""Los ataques de la Hiena Carroñera contra el recluta de trapo. Cada uno está en carronera_tabla.py con su daño, su estado y cómo se esquiva; aquí se
actúan los dos a la vez, y se ve qué le hace el estado al que lo recibe.

Todo va al ritmo del tambor: un golpe es medio segundo y cuatro son un compás. El primer golpe de casi todos cae en el segundo 2, al empezar el segundo
compás, y el aviso parte los golpes de tambor que diga la tabla antes. IMP guarda el segundo de cada golpe.
La hiena mira a +z; el recluta la mira a ella. En su propio piso, +z también es «hacia la hiena».
"""
import math
import numpy as np
from marcial import *
import carronera_cuerpo as L, recluta as Q, carronera as Ca, carronera_tabla as TB
from carronera_cuerpo import empuña, DOS, NADA, NADAP, ESPALDA, PERCHA, PALO, BORDE, TAM, NT, GM
from carronera_fx import *
from comando_ataques import rec, toque, SUELTO, AIRE, BOCARRIBA, BOCABAJO, vuela, une_k
from zorrillo_ataques import a_ciegas
from rockero_ataques import lento, arrastra, SENTON

B = TB.TIEMPO; ATQ, IMP = {}, {}
def atq(nombre, T, golpes=()):
    """T y golpes en golpes de tambor (medio segundo)."""
    def dec(f): ATQ[nombre] = (round(T*B, 4), f); IMP[nombre] = tuple(round(g*B, 4) for g in golpes); return f
    return dec
def desde(nombre, i=0): return max(.02, IMP[nombre][i] - TB.DE[nombre]['aviso'])
def cuenta(nombre, i=0):
    """Los segundos en que suena el tambor antes del golpe: BOM, BOM... y al último pega ella."""
    a = TB.DE[nombre]; h = IMP[nombre][i]; k = int(round(a['aviso']/B)); return tuple(round(max(.06, h - B*(k - j)), 3) for j in range(k))

# ------------------------------------------------------------------------------ la hiena
GU = L.GUARDIA; MD0, MI0 = GU['mD'], GU['mI']
def hi(x=0, z=0, yaw=0, y=0, k=1.0, **e):
    """En guardia, parada en (x, z) y mirando hacia yaw."""
    R = ry(math.radians(yaw)); o = dict(raiz=(x, y, z), gir=(0, yaw, 0))
    for l in 'DI': p = GU['p' + l]; v = R @ (V(*p['v'])*V(k, 1, k)); o['p' + l] = pie(x + v[0], z + v[2], yaw + p['g'][0], p['g'][1], arco=.07)
    return dict(o, **e)
POSE = dict(cad=GU['cad'], cadg=GU['cadg'], cin=GU['cin'], pec=GU['pec'], tw=GU['tw'], cab=GU['cab'])
VUELVE = lambda t, d=.40, x=0, z=0, yaw=0, **e: [(t, dict(dict(hi(x, z, yaw), mD=MD0, mI=MI0, **POSE), cola=(0, 0), crin=0, mira=(0, 0), **e), 's', d)]
QUIEN = lambda: [(0, dict(c='bravo'))]
def late(T, sube_=.02):
    """Tizón le pega al tambor en cada segundo de T."""
    o = []
    for g in T: o += [(max(.0, g - .16), dict(golpe=0, ti=(sube_, 0, 0, 0), tala=(.6, .12))), (g, dict(golpe=1, ti=(0, 0, 0, 0)), 'a', .09), (g + .16, dict(golpe=0, tala=(.12, .12)), 'd', .12)]
    return o
def piso_(x, z, yaw=0, y=0, g=None, s=1.0, arco=0.0): return lugar('piso', (x, y, z), g or (0, yaw, 0), s, arco=arco)
def izq(x=-.52, y=.95, z=.45, d=(-.1, .2, 1), n=(.9, -.2, 0), pose='garra', codo=(-.95, -.4, -.4), en='raiz', **k): return mano((x, y, z), en, d, n, pose, codo=codo, **k)
def der(x=.52, y=.95, z=.45, d=(.1, .2, 1), n=(-.9, -.2, 0), pose='garra', codo=(.95, -.4, -.4), en='raiz', **k): return mano((x, y, z), en, d, n, pose, codo=codo, **k)
def ruge(t, d=.6, b=40): return [(t, dict(boca=b, grun=1, crin=1), 'd', .12), (t + d, dict(boca=0, grun=.2), 's', .18)]
def risa_(t, d=.9, b=26): return [(t, dict(boca=b, comis=(1, 1), risa=1), 'd', .10), (t + d, dict(boca=0, risa=0), 's', .15)]
def jadea(t, n=3, cada=.26): return [q for i in range(n) for q in ((t + cada*i, dict(pec=(19, 0, 0), cad=(0, -.115, -.05), boca=12, lengua=.5), 's', cada*.45), (t + cada*(i + .5), dict(pec=(10, 0, 0), cad=(0, -.085, -.05), boca=6, lengua=.3), 's', cada*.45))]
def pasos_(K, paso=.30):
    """Camina pesado: [(segundo, x, z, yaw)], un pie por vez."""
    o = []
    for i, (t, x, z, yaw) in enumerate(K): h = hi(x, z, yaw); a, b = ('pD', 'pI') if i % 2 == 0 else ('pI', 'pD'); o += [(t, {a: h[a], 'raiz': h['raiz'], 'gir': h['gir']}, 's', paso), (t + paso*.5, {b: h[b]}, 's', paso*.8)]
    return o
ALTO = empuña((.440, 1.700, -.060), (.10, .42, -.90), (0, .9, .4), codo=(1, .3, .2)); ARRIBA2 = mano((0, -.155, 0), 'Cuchilla', (0, 0, 1), (1, 0, 0), 'agarra', codo=(-1, .2, .2))
FRENTE = lambda y=1.02, z=.70, b=-.05: empuña((.140, y, z), (-.10, b, 1), (0, -1, 0), codo=(.9, -.3, -.3))
HOMBRO_ = empuña((.430, 1.080, .330), (.30, .62, -.72), (.10, .75, .65), codo=(.9, -.7, -.1))          # la cuchilla descansa en el hombro
TI_FELIZ = lambda t, d=.8: [(t, dict(tfel=1, tceja=0, tboca=.6), 'p', .01), (t + d, dict(tfel=0, tceja=.4, tboca=0), 'p', .01)]
TI_VUELA = lambda t, d=.5, h=.10: [(t, dict(tvu=1, ti=(h, 0, 0, 0)), 's', .12), (t + d, dict(tvu=0, ti=(0, 0, 0, 0)), 's', .16)]
TI_SUSTO = lambda t, d=.8: [(t, dict(tala=(.9, .9), tore=1, tceja=-1, tboca=.5), 's', .10), (t + d, dict(tala=(.12, .12), tore=0, tceja=.4, tboca=0), 's', .2)]

# ------------------------------------------------------------------------------ el recluta
def al_reves(x, z, D, yaw=180.0, x0=0.0):
    """De un punto del mundo al piso del recluta, que está en (x0, D) mirando hacia yaw."""
    R = ry(math.radians(yaw)).T; v = R @ V(x - x0, 0, z - D); return float(v[0]), float(v[2])
AY = lambda t, z=-.18, x=0.0, d=.16: [(t, dict(c='ay')), (t + d, dict(rec(x, z), cad=(0, -.08, -.03)), 'd', d)]
FIRME = dict(cad=(0, -.035, 0), cadg=(5, 0, 0), pec=(6, 0, 0), cab=(-2, 0, 0), mD=Q.GUARDIA['mD'], mI=Q.GUARDIA['mI'])
TIESO = dict(mD=mano((.200, .560, .030), 'raiz', (.05, -1, 0), (-1, 0, 0), 'plana'), mI=mano((-.200, .560, .030), 'raiz', (-.05, -1, 0), (1, 0, 0), 'plana'))

# ============================================================================== 1. el tajo: lo clava como estaca
@atq('Tajo', 8, (4,))
def _(IM):
    h = IM[0]; D = 1.95; t0 = desde('Tajo'); bo = cuenta('Tajo')
    K = une_k([(0, dict(c='serio')), (.55, dict(c='enojo')), (.70, dict(mD=empuña((.560, .960, .260), (.45, .85, -.10), (0, 0, 1))), 's', .3), (1.30, dict(hi(0, -.10), mD=ALTO, mI=ARRIBA2, tw=30, cadg=(2, 0, 0), cin=(-4, 0, 0), pec=(-8, 0, 0), cad=(0, -.03, -.08), cab=(-8, 0, 0), crin=.6), 's', .45), (h - .13, dict(tw=36, cad=(0, -.05, -.10)))],
              [(h - .02, dict(mD=FRENTE(1.12, .74, .25), c='esfuerzo'), 'a', .13), (h, dict(boca=30, grun=1), 'd', .06), (h + .03, dict(hi(0, .26), tw=-20, cadg=(20, 0, 0), pec=(22, 0, 0), cin=(16, 0, 0), cad=(0, -.17, .08), cab=(8, 0, 0)), 'a', .18), (h + .10, dict(mD=empuña((.130, .560, .800), (-.10, -.40, 1), (0, -1, -.4), codo=(.9, -.2, -.4))), 'l', .10), (h + .34, dict(boca=0, grun=.2, crin=0))],
              # quedó clavada: tira una vez, tira dos...
              [(2.62, dict(c='sorpresa', cab=(16, 0, 6))), (2.80, dict(cad=(0, -.10, -.10), cadg=(8, 0, 0), pec=(6, 0, 0), c='esfuerzo'), 's', .12), (2.94, dict(cad=(0, -.15, .02), cadg=(18, 0, 0), pec=(18, 0, 0))), (3.06, dict(cad=(0, -.10, -.14), cadg=(4, 0, 0), pec=(2, 0, 0)), 's', .12), (3.20, dict(cad=(0, -.15, .0), cadg=(18, 0, 0), pec=(18, 0, 0))), (3.32, dict(hi(0, -.14), cad=(0, -.04, -.16), cadg=(-10, 0, 0), pec=(-8, 0, 0), cin=(0, 0, 0), mD=empuña((.300, 1.300, .300), (.2, 1, -.3), (0, .3, 1)), mI=izq(-.6, 1.2, .3), c='sorpresa', boca=14), 'a', .12)], VUELVE(3.72, .34, c='serio', boca=0, grun=0), late(bo), TI_SUSTO(h, .5), TI_FELIZ(3.35, .5))
    R = une_k(QUIEN(), [(1.2, dict(c='duda', cab=(-12, 0, 6))), (1.55, dict(c='susto', cab=(-26, 0, 0)))], [(h, dict(c='ay')), (h + .05, dict(raiz=(0, -.34, 0), pD=pie(.09, -.03, 20, 0, -.34), pI=pie(-.09, .04, -20, 0, -.34), cab=(6, 0, 0), **TIESO), 'l', .05), (h + .05, dict(aplasta=.86), 'l', .05), (h + .30, dict(aplasta=1.0), 'R', .24), (h + .55, dict(c='mareo')), (2.9, dict(c='duda', cab=(26, 20, 0)), 's', .2), (3.3, dict(cab=(26, -20, 0)), 's', .2)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (26, 0, 0), (10, 0, 0), cad=(0, -.04, 0), tp=.07)]], est=[(h - .13, h + .10, 'C', 0)], fx=lambda t, C: une(bom(t, bo, C, 'danio'), marca('danio', t, t0, h, (0, D), .9), estalla(0, t, h, (0, 1.12, D - .12), 1.2, piso=False), onda('danio', t, h + .06, 0, D - .15, 1.3), corte(t, h + .07, (-.04, D - .42), 0, .9, 3.4), terrones(t, h + .06, (0, .05, D - .05), 8, .9, 2.4, .9), terrones(t, 3.24, (-.02, .05, D - .5), 5, .8, 2.0, .6), palabra_('FxTajo_', t, h + .01, (-.30, 1.80, D - .1), 1.0), mareado(t, h + .35, 3.9)))

# ============================================================================== 2. tres tajos: marca
@atq('Tres_tajos', 10, (4, 5, 6))
def _(IM):
    a, b, c_ = IM; D = 2.0; t0 = desde('Tres_tajos'); bo = cuenta('Tres_tajos'); z = (0, .25, .50) if JUEGO else (0, .52, 1.05); S = .54          # en el juego avanza la mitad: el jugador no sale empujado con cada tajo
    LD = empuña((.700, 1.180, .060), (.75, .55, -.35), (.2, -.1, 1), codo=(1, 0, -.4)); C1_ = empuña((.120, 1.060, .780), (.10, .10, 1), (-1, -.3, 0), codo=(.9, -.3, -.3)); LI = empuña((-.280, 1.000, .420), (-.90, .30, -.10), (-.2, 0, 1), codo=(.8, -.4, .5)); C2_ = empuña((.150, 1.080, .780), (-.05, .15, 1), (1, -.2, 0), codo=(.9, -.3, -.3))
    K = une_k([(0, dict(c='serio')), (.5, dict(c='astuto', comis=(.8, .3))), (1.25, dict(hi(0, -.05), mD=LD, tw=40, cad=(0, -.10, -.05), c='enojo', crin=.5, comis=(0, 0)), 's', .4),
               (a, dict(hi(0, .16), mD=C1_, tw=0, cad=(0, -.12, .04)), 'a', .16), (a + .13, dict(mD=LI, tw=-40), 'd', .13), (a, dict(boca=26, grun=1), 'd', .05), (a + .18, dict(boca=6)), (b - .10, dict(hi(0, z[1])), 's', .24),
               (b, dict(hi(0, z[1] + .14), mD=C2_, tw=0), 'a', .15), (b + .13, dict(mD=LD, tw=38), 'd', .13), (b, dict(boca=26), 'd', .05), (b + .18, dict(boca=6)), (c_ - .16, dict(hi(0, z[2]), mD=ALTO, tw=30, cadg=(4, 0, 0), pec=(-2, 0, 0), cin=(2, 0, 0), cad=(0, -.05, -.05)), 's', .2),
               (c_, dict(hi(0, z[2] + .22), mD=FRENTE(1.00, .78, -.05), mI=DOS, tw=-16, cadg=(18, 0, 0), pec=(20, 0, 0), cin=(14, 0, 0), cad=(0, -.15, .06), c='esfuerzo', boca=34), 'a', .15), (c_ + .10, dict(mD=empuña((.12, .62, .80), (-.08, -.30, 1), (0, -1, 0), codo=(.9, -.2, -.4))), 'd', .10), (c_ + .4, dict(boca=0, grun=.2))],
              # cuchilla al hombro y un guiño
              [(3.75, dict(hi(0, z[2] + .05), mD=HOMBRO_, mI=mano((-.330, .800, .180), 'raiz', (.6, -.3, .3), (.6, 0, -.6), 'puno', codo=(-1, .1, -.5)), cadg=(4, 0, 0), cin=(4, 0, 0), pec=(4, 0, 0), cad=(0, -.05, -.02), tw=0, cab=(-4, 0, 6), c='orgullo', comis=(1, .5), crin=0), 's', .42), (4.10, dict(parp=(0, 1)), 's', .08), (4.35, dict(parp=0))], VUELVE(4.82, .30, 0, z[2] + .05, c='serio', comis=(.1, .1)), late(bo + (a, b)), TI_FELIZ(c_ + .1, 1.0))
    r = lambda q: -q
    R = une_k(QUIEN(), [(1.5, dict(c='susto', cab=(-10, 0, 0)))], [(a, dict(c='ay')), (a + .16, dict(rec(-.05, r(.46)), cad=(0, -.09, -.02), tw=-26), 'd', .15), (b - .08, dict(c='susto')), (b, dict(c='ay')), (b + .16, dict(rec(.05, r(1.0)), tw=26), 'd', .15), (c_ - .1, dict(c='susto', cab=(-22, 0, 0), tw=0)), (c_, dict(c='ay')), (c_ + .16, dict(rec(0, r(1.36)), cad=(0, -.14, -.02)), 'd', .15), (3.7, dict(c='duda', cab=(-24, 0, 0)), 's', .2), (4.2, dict(c='susto', cab=(-30, 10, 0)))])
    return dict(D=D, K=K, R=[R], hit=[[toque(a, (0, 34, 10), (0, 20, 0)), toque(b, (0, -34, -10), (0, -20, 0)), toque(c_, (30, 0, 0), (14, 0, 0))]], est=[(a - .14, a + .12, 'C', 0), (b - .13, b + .12, 'C', 1), (c_ - .14, c_ + .10, 'C', 2)], fx=lambda t, C: une(bom(t, bo + (a, b), C, 'marcado'), marca('marcado', t, t0, a, (0, D), 1.0), marca('marcado', t, a + .02, b, (0, D + z[1]), 1.0), marca('marcado', t, b + .02, c_, (0, D + z[2]), 1.0), *[estalla(i, t, g, (0, 1.05, D + q - .1), 1.0, 'marcado' if i == 2 else None, piso=False) for i, (g, q) in enumerate(((a, 0), (b, z[1]), (c_, z[2])))], onda('marcado', t, c_, 0, D + z[2], 1.2), corte(t, c_ + .1, (-.03, D + z[2] - .43), 0, .8, 4.6), palabra_('FxTajo2', t, a + .01, (-.35, 1.65, D), .80, .4), palabra_('FxTajo2', t, b + .01, (.30, 1.75, D + z[1]), .95, .4), palabra_('FxTajo_', t, c_ + .01, (-.25, 1.95, D + z[2]), 1.15), marcado(t, c_ + .4, 4.9)))

# ============================================================================== 3. revés oxidado: debilita
@atq('Reves', 8, (4,))
def _(IM):
    h = IM[0]; D = 1.95; t0 = desde('Reves'); bo = cuenta('Reves')
    CARGA = empuña((-.360, 1.020, .330), (-.88, .22, -.42), (-.3, 0, 1), codo=(.6, -.3, .7)); PEGA = empuña((.080, 1.020, .800), (-.12, .04, 1), (1, 0, 0), codo=(.9, -.2, -.3)); SIGUE = empuña((.780, 1.080, .240), (.92, .12, -.38), (.2, 0, -1), codo=(1, -.2, -.3))
    K = une_k([(0, dict(c='serio')), (.6, dict(c='concentra')), (1.30, dict(hi(0, -.04, 0, 0, 1.12), mD=CARGA, mI=izq(-.60, .90, -.20, (-.3, -.2, -1), (.5, -1, 0)), tw=-56, cad=(0, -.16, -.03), cadg=(12, 0, 0), cin=(10, 0, 0), pec=(8, 0, 0), cab=(4, 0, -4), c='enojo', crin=.5), 's', .48), (h - .16, dict(tw=-62, cad=(0, -.18, -.04)))],
              [(h, dict(mD=PEGA, tw=-4, hi=0) if False else dict(mD=PEGA, tw=-4), 'a', .17), (h + .16, dict(mD=SIGUE, tw=58), 'd', .16), (h - .04, dict(c='esfuerzo', boca=30, grun=1)), (h + .02, dict(hi(0, .10, 0, 0, 1.12), cad=(0, -.14, .04)), 'a', .18), (h + .40, dict(boca=0, grun=.2))],
              # le pasa la lengua al óxido: no le gustó
              [(2.72, dict(hi(0, .04), mD=empuña((.240, 1.180, .520), (-.55, .82, .05), (.0, -.05, 1), codo=(.9, -.6, -.1)), mI=MI0, tw=6, cad=(0, -.07, -.03), c='concentra', cab=(2, 10, -8), crin=0), 's', .40), (2.95, dict(boca=12, lengua=1, cab=(8, 14, -14)), 's', .16), (3.12, dict(cab=(-6, 14, -14)), 's', .16), (3.22, dict(lengua=.4, c='asco', boca=16, cab=(-4, -10, 8)), 's', .12), (3.50, dict(boca=0, lengua=0))], VUELVE(3.80, .32, c='serio'), late(bo), TI_VUELA(h - .10, .45, .12))
    R = une_k(QUIEN(), [(1.45, dict(c='susto', cab=(-6, 0, 0)))], [(h, dict(c='ay')), (h + .62, dict(raiz=(.10, 0, -.34), gir=(0, 720, 0), pD=pie(.10, -.30, 716, 20), pI=pie(.06, -.40, 724, 20), mD=mano((.44, .92, 0), 'raiz', (1, .1, 0), (0, -1, 0), 'abierta'), mI=mano((-.44, .92, 0), 'raiz', (-1, .1, 0), (0, -1, 0), 'abierta')), 'd', .62), (2.75, dict(rec(.06, -.32), gir=(0, 720, 0), pD=pie(.21, -.40, 744), pI=pie(-.07, -.20, 700), c='mareo', cad=(0, -.12, .03), cadg=(20, 0, 0), pec=(24, 0, 0), cab=(24, 0, 0), **SUELTO), 's', .3), (3.4, dict(cab=(28, 0, 8), c='duda'))])
    # el giro se cuenta en vueltas enteras
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (0, 40, 12), (0, 26, 0))]], est=[(h - .18, h + .16, 'C', 1)], fx=lambda t, C: une(bom(t, bo, C, 'debilitado'), cuna('debilitado', t, t0, h, (0, .15), 2.5), estalla(4, t, h, (.05, 1.0, D - .14), 1.15, 'debilitado', piso=False), palabra_('FxZas', t, h + .01, (.05, 1.75, D), 1.05), chispas(t, [(h - .02, h + .08)], (0, 1.0, D - .1), 9, 1.1, (.9, .4, 0)), debilitado(t, 2.55, 3.95)))

# ============================================================================== 4. cabezazo de olla: aturde
@atq('Cabezazo', 8, (4,))
def _(IM):
    h = IM[0]; D = 1.55; t0 = desde('Cabezazo'); bo = cuenta('Cabezazo'); ATRASB = dict(mD=empuña((.660, .760, -.260), (.35, .10, -.93), (0, -1, 0), codo=(1, .2, -.3)), mI=izq(-.64, .72, -.26, (-.3, -.5, -.8), (.6, -.6, 0)))
    raspa = [(t, dict(pD=pie(.265, z_, 24, ta, y_)), 's', .13) for t, z_, ta, y_ in ((.70, -.18, 10, .04), (.86, -.40, 0, .0), (1.02, -.16, 10, .05), (1.18, -.38, 0, .0))]
    K = une_k([(0, dict(c='serio')), (.5, dict(c='furia')), (.95, dict(cad=(0, -.17, -.12), cadg=(24, 0, 0), cin=(14, 0, 0), pec=(16, 0, 0), cab=(44, 0, 0), tw=0, raiz=(0, 0, -.10), ore=((40, 0), (40, 0)), crin=.8, **ATRASB), 's', .42)], raspa, [(h - .20, dict(cad=(0, -.20, -.18), raiz=(0, 0, -.16))), (h, dict(hi(0, .32), cad=(0, -.15, .16), cadg=(34, 0, 0), pec=(20, 0, 0), cab=(56, 0, 0), **ATRASB), 'a', .17), (h, dict(boca=6, c='esfuerzo')), (h + .10, dict(raiz=(0, 0, .24)), 'd', .10)],
              # a ella también le quedó sonando, y la olla se le bajó hasta los ojos
              [(h + .02, dict(olla=(0, 0, 0))), (h + .16, dict(tapa=1), 'a', .12), (2.45, dict(hi(0, -.02), cad=(0, -.05, -.02), cadg=(4, 0, 0), cin=(4, 0, 0), pec=(6, 0, 0), cab=(-4, 0, 14), ore=((0, 0), (0, 0)), mD=empuña((.62, .86, .22), (.5, .7, .2), (0, 0, 1)), mI=izq(-.62, 1.0, .20, (-.8, .2, .4), (0, -1, 0), 'abierta'), c='mareo', crin=0), 's', .32), (2.72, dict(cab=(-2, 0, -14)), 's', .24), (2.98, dict(cab=(0, 0, 10)), 's', .22), (3.14, dict(mI=mano((-.150, 1.600, .500), 'raiz', (.2, .9, -.3), (.2, 0, -1), 'suave', codo=(-1, 0, .1)), cab=(4, 0, 0)), 's', .2), (3.32, dict(olla=(.03, -8, 0), tapa=0, c='sorpresa'), 'r', .14), (3.50, dict(olla=(0, 0, 0), c='verguenza', comis=(.8, .8)))], VUELVE(3.84, .30, c='serio', comis=(.1, .1)), late(bo), TI_SUSTO(h, .7))
    EXT = lambda t, q: {'+olla': (.012*math.sin((t - h)*75)*math.exp(-3.2*(t - h)), 4*math.sin((t - h)*62)*math.exp(-3.2*(t - h)), 0)} if h < t < h + 1.2 else {}
    R = une_k(QUIEN(), [(1.0, dict(c='duda', cab=(0, 0, 10))), (1.6, dict(c='susto', cab=(-10, 0, 0)))], AY(h, -.32), [(h + .22, dict(c='mareo', cad=(0, -.06, 0), **SUELTO)), (2.6, dict(cab=(6, 0, 16), cadg=(4, 0, 6)), 's', .3), (2.95, dict(cab=(6, 0, -16), cadg=(4, 0, -6)), 's', .3), (3.3, dict(cab=(6, 0, 12), cadg=(4, 0, 5)), 's', .3), (3.7, dict(cab=(2, 0, 0), cadg=(4, 0, 0)))])
    EXR = lambda t, q: {'+cab': (0, 7*math.sin((t - h)*70)*math.exp(-3*(t - h)), 0), '+pec': (0, 5*math.sin((t - h)*70 + 1)*math.exp(-3*(t - h)), 0)} if h < t < h + 1.2 else {}
    return dict(D=D, K=K, R=[R], extra=EXT, extraR=[EXR], hit=[[toque(h, (-34, 0, 0), (-14, 0, 0))]], fx=lambda t, C: une(bom(t, bo, C, 'aturdido'), marca('aturdido', t, t0, h, (0, D), .9), estalla(1, t, h, (0, 1.20, D - .14), 1.2, 'aturdido', piso=False), palabra_('FxClong', t, h + .01, (0, 2.15, D - .3), 1.05, .8, tiembla=.02), *[bom(t, [h + .02 + .10*i], C, ('aturdido', 'danio', 'empujado')[i], .8, 'Olla') for i in (0, 2)], mareado(t, h + .10, 3.9), {k: v for k, v in terrones(t, .86, (.27, .04, -.42), 3, .55, 1.5, .5, (0, 0, -1.2), 0, .5).items()}, {k: v for k, v in terrones(t, 1.18, (.27, .04, -.42), 3, .55, 1.5, .5, (0, 0, -1.2), 3, .5).items()}))

# ============================================================================== 5. desentierro: eleva
@atq('Desentierro', 10, (4, 7))
def _(IM):
    h, ca = IM; D = 1.85; t0 = desde('Desentierro'); bo = cuenta('Desentierro'); pl = 1.32
    CLAVA = empuña((.100, .860, .620), (-.04, -.62, .78), (0, -.78, -.62), codo=(.9, .1, -.3)); LEVA = empuña((.080, .300, .420), (.0, .20, 1), (0, -1, .2), codo=(1, .2, -.3)); SALE = empuña((.200, 1.460, .560), (.1, .80, .50), (0, .5, -.8), codo=(1, -.4, .1))
    K = une_k([(0, dict(c='serio')), (.45, dict(c='astuto', comis=(.9, .3))), (.98, dict(mD=empuña((.200, 1.520, .260), (0, -.45, .90), (0, -.9, -.45), codo=(1, .3, .1)), mI=DOS, cadg=(0, 0, 0), cin=(0, 0, 0), pec=(-4, 0, 0), cad=(0, -.02, -.06), cab=(8, 0, 0), tw=0, c='concentra'), 's', .42), (pl, dict(hi(0, .06), mD=CLAVA, cadg=(16, 0, 0), cin=(12, 0, 0), pec=(16, 0, 0), cad=(0, -.12, .02), boca=14), 'a', .13), (h - .14, dict(mD=LEVA, cad=(0, -.30, -.12), cadg=(20, 0, 0), pec=(22, 0, 0), cin=(12, 0, 0), cab=(-6, 0, 0), c='esfuerzo', boca=0, crin=.6), 's', .42)],
              [(h + .02, dict(mD=SALE, cad=(0, .02, -.05), cadg=(-12, 0, 0), pec=(-12, 0, 0), cin=(-6, 0, 0), cab=(-20, 0, 0), raiz=(0, .05, .02), boca=36, grun=1), 'a', .16), (h + .20, dict(raiz=(0, 0, .02))), (h + .5, dict(c='sorpresa', boca=8, grun=0, crin=0, cab=(-44, 0, 0), mira=(0, 14)), 's', .25)],
              # se pone la mano de visera y lo sigue; cuando cae, ni mira
              [(2.75, dict(hi(0, -.02), mD=HOMBRO_, mI=mano((-.130, 1.640, .520), 'raiz', (.9, .2, .2), (0, -1, .1), 'plana', codo=(-1, .1, .1)), cadg=(2, 0, 0), cin=(2, 0, 0), pec=(0, 0, 0), cad=(0, -.05, -.03), tw=0, boca=0), 's', .34), (ca - .12, dict(cab=(-20, 0, 0))), (ca + .02, dict(cab=(14, 0, 0), c='dolor', mira=(0, 0)), 'd', .12), (ca + .45, dict(c='orgullo', comis=(1, .4), cab=(-2, 0, 6)))], VUELVE(4.72, .34, c='serio', comis=(.1, .1)), late(bo), TI_VUELA(h, .5, .16))
    V_ = vuela(h + .03, -.06, .95, 1.55, ca - h - .06, x=.0, gx=-90, gz=0, g0=(0, 0, 0), resbala=.12, plato=False)
    R = une_k(QUIEN(), [(pl, dict(c='duda', cab=(34, 0, 0))), (1.72, dict(c='susto')), (h - .16, dict(raiz=(0, .05, 0))), (h + .02, dict(raiz=(0, .30, -.02), **AIRE), 'a', .12)], V_)
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (24, 0, 0), (14, 0, 0))]], est=[(h - .13, h + .10, 'C', 0)], fx=lambda t, C: une(bom(t, bo, C, 'elevado'), marca('elevado', t, t0, h, (0, D), 1.0), terrones(t, pl, (0, .05, D - .55), 5, .6, 1.6, .6, dur=.5), {} if t < pl else {'FxFoso': dict(p=(0, .002, D - .20), s=(.35 + .85*sube(t, h - .3, h + .02)*(1 - .0),)*3)}, terrones(t, h, (0, .10, D - .1), 9, 1.25, 4.6, .9, (0, 0, .3), 0, 1.0), estalla(2, t, h, (0, .55, D - .1), 1.25, 'elevado', piso=False), onda('elevado', t, h, 0, D, 1.3), palabra_('FxFuera', t, h + .02, (-.55, 1.60, D - .2), 1.05, .7), elevado(t, h + .06, ca - .05, C), onda('danio', t, ca, 0, D + .8, 1.2), estalla(5, t, ca, (0, .20, D + .8), .9, piso=False), mareado(t, ca + .4, 4.95, p=(0, 1.12, .28), r=.18)))

# ============================================================================== 6. cae la jefa: derriba
SENTADA = dict(cad=(0, 0, 0), cadg=(-6, 0, 0), cin=(12, 0, 0), pec=(16, 0, 0), tw=0, cab=(4, 0, 0))
def pies_sentada(z, x=0.0, a=1.0): return dict(pD=pata((x + .300*a, .100, z + .560), (.30, .92, .30), (.0, -.35, .94), en='piso', rod=(.45, 1, .3)), pI=pata((x - .300*a, .100, z + .560), (-.30, .92, .30), (.0, -.35, .94), en='piso', rod=(-.45, 1, .3)))
YS = -.560
@atq('Aplaston', 12, (4,))
def _(IM):
    h = IM[0]; D = 3.0; t0 = desde('Aplaston'); bo = cuenta('Aplaston'); sa = 1.30; zs = D - .02
    LADOS = dict(mD=empuña((.760, .620, .280), (.80, .25, .45), (0, -1, 0), codo=(1, .2, -.4)), mI=izq(-.70, .30, .10, (-.5, -.6, .3), (0, -1, 0), 'plana'))
    K = une_k([(0, dict(c='astuto', comis=(1, .4))), (.62, dict(cad=(0, -.30, -.08), cadg=(24, 0, 0), pec=(18, 0, 0), cin=(12, 0, 0), cab=(-14, 0, 0), mD=empuña((.66, .60, -.20), (.5, .1, -.8), (0, -1, 0), codo=(1, .1, -.3)), mI=izq(-.66, .56, -.22, (-.3, -.6, -.7), (.5, -.7, 0)), tw=0, c='concentra', crin=.4), 's', .42), (.86, dict(cola=(.6, 1))), (1.00, dict(cola=(.6, -1))), (1.14, dict(cola=(.6, 1), cad=(0, -.34, -.10)))],
              [(sa, dict(cad=(0, .02, 0), cadg=(4, 0, 0), pec=(4, 0, 0), cin=(2, 0, 0), raiz=(0, .10, .10), pD=pie(.265, -.05, 24, 48), pI=pie(-.255, .13, -14, 48), c='ilusion', boca=26), 'a', .12), (1.62, dict(raiz=(0, 1.35, 1.75), gir=(0, 0, 0), pD=pata((.30, .52, .42), (.2, .6, .8), (0, -1, .3)), pI=pata((-.30, .56, .40), (-.2, .6, .8), (0, -1, .3)), mD=empuña((.76, 1.40, .10), (.6, .8, 0), (0, 0, 1), codo=(1, .2, 0)), mI=izq(-.76, 1.40, .10, (-.7, .7, 0), (0, 0, 1), 'abierta'), cadg=(-4, 0, 0), cola=(1, 0)), 'd', .32), (1.74, dict(raiz=(0, 1.38, 2.25)), 's', .12), (h, dict(raiz=(0, YS + .06, zs), **pies_sentada(zs), c='esfuerzo', boca=10), 'A', .26), (h + .02, dict(**SENTADA)), (h + .06, dict(raiz=(0, YS, zs), aplasta=.86, **LADOS), 'l', .06), (h + .36, dict(aplasta=1.0), 'R', .30), (h + .1, dict(cola=(0, 0)))],
              # «¿dónde se metió?»
              [(2.70, dict(c='orgullo', comis=(1, .6), boca=0, cab=(-6, 0, 0), crin=0)), (3.05, dict(c='alerta', cab=(6, 44, 0), comis=(.1, .1)), 's', .26), (3.45, dict(cab=(6, -44, 0)), 's', .30), (3.85, dict(cad=(.05, .06, 0), cadg=(-2, 0, 15), cin=(6, 0, -8), cab=(48, 24, 0), c='sorpresa', mira=(0, -10)), 's', .30), (4.30, dict(c='verguenza', comis=(.8, .8), cab=(20, 0, 8), mira=(0, 0)))],
              [(4.70, dict(cad=(0, .03, .08), cadg=(16, 0, 0), cin=(12, 0, 0), pec=(20, 0, 0), cab=(6, 0, 0), c='esfuerzo', boca=12, mira=(0, 0), mD=empuña((.42, .52, .66), (.1, -.75, .45), (0, -.4, -1), codo=(1, 0, -.3)), mI=izq(-.40, .34, .60, (-.2, -.6, .8), (0, -1, 0), 'plana')), 's', .32), (5.05, dict(hi(0, zs + .42), raiz=(0, 0, zs + .42), cad=(0, -.20, .0), mD=empuña((.42, .78, .52), (.1, -.70, .50), (0, -.4, -1), codo=(1, 0, -.3))), 's', .36)], VUELVE(5.42, .32, 0, zs + .42, c='serio', boca=0, comis=(.1, .1)), late(bo), TI_VUELA(sa, .9, .20), TI_SUSTO(h + .1, .6))
    P_ = dict(pD=pie(.20, .02, 60), pI=pie(-.20, .02, -60), mD=mano((.40, .14, .10), 'raiz', (1, 0, .2), (0, -1, 0), 'abierta'), mI=mano((-.40, .14, .10), 'raiz', (-1, 0, .2), (0, -1, 0), 'abierta'))
    R = une_k(QUIEN(), [(1.35, dict(c='duda', cab=(-30, 0, 0))), (1.70, dict(c='susto', cab=(-52, 0, 0)))], [(h, dict(c='ay')), (h + .03, dict(aplasta=.13, cad=(0, -.05, 0), cab=(0, 0, 0), **P_), 'l', .03), (h + .5, dict(c='ko')), (4.85, dict(aplasta=.13)), (5.10, dict(aplasta=.30)), (5.30, dict(aplasta=1.0, c='mareo'), 'R', .22)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (0, 0, 0), (0, 0, 0))]], fx=lambda t, C: une(bom(t, bo, C, 'derribado'), marca('derribado', t, t0, h, (0, D), 1.5), estalla(3, t, h, (0, .35, D + .1), 1.7, 'derribado', piso=False), onda('derribado', t, h, 0, D, 2.2, .5), onda('danio', t, h + .07, 0, D, 1.5, .4), grieta(t, h, (0, D), 1.55, 5.4), terrones(t, h, (0, .08, D), 9, 1.2, 3.0, 2.2), palabra_('FxPum', t, h + .01, (0, 2.45, D), 1.15, .8), mareado(t, 3.75, 5.45, p=(0, 1.36, 0))))

# ============================================================================== 7. bocado con sal: se cura
@atq('Bocado', 9, (4,))
def _(IM):
    h = IM[0]; D = 1.55; t0 = desde('Bocado'); bo = cuenta('Bocado'); SA = lambda y, gz=0: mano((-.180, y, .820), 'raiz', (.2, .3, 1), (.9, -.2, 0), 'agarra', codo=(-1, .1, -.1)); sal0, sal1 = .74, 1.52
    EN_I = lambda g=(165, 0, 0): lugar('ManoI', (.0, .0, .0), g)
    K = une_k([(0, dict(c='serio')), (.22, dict(mI=mano((-.330, .800, .120), 'raiz', (.5, -.6, .1), (.6, 0, -.5), 'agarra', codo=(-1, 0, -.4)), c='astuto', comis=(1, .6), lengua=.8, boca=8), 's', .2), (.26, dict(salero=EN_I()), 'p', .01), (.56, dict(mI=SA(1.52), cadg=(8, 0, 0), pec=(6, 0, 0), cab=(-4, 0, 6), cad=(0, -.05, -.02), mD=empuña((.66, .80, .00), (.55, .55, -.45), (0, 0, 1), codo=(1, 0, -.4))), 's', .3)], [q for i in range(4) for q in ((.76 + .19*i, dict(mI=SA(1.44)), 'a', .08), (.85 + .19*i, dict(mI=SA(1.55)), 'd', .08))], [(1.60, dict(mI=izq(-.46, 1.00, .30, (-.1, .4, .8), (.9, 0, .1), 'agarra'), c='furia', lengua=0, boca=46, grun=1, cad=(0, -.12, -.14), cadg=(20, 0, 0), pec=(4, 0, 0), cab=(-18, 0, 0), crin=.7, comis=(0, 0)), 's', .28), (h - .16, dict(boca=50)), (h, dict(hi(0, .20), cad=(0, -.10, .15), cadg=(28, 0, 0), pec=(20, 0, 0), cin=(12, 0, 0), cab=(14, 0, 0)), 'A', .15), (h, dict(boca=10, c='esfuerzo'), 'a', .05)],
              [(h + .18, dict(cab=(-16, 20, 10), pec=(2, 0, 0), cadg=(8, 0, 0), cad=(0, -.05, .06), crin=0), 's', .18), (h + .38, dict(cab=(-16, -20, -10)), 's', .18), (h + .58, dict(cab=(-10, 14, 6)), 's', .18), (h + .74, dict(cab=(10, 0, 0), boca=30, pec=(14, 0, 0), cadg=(14, 0, 0)), 'd', .10)],
              # mastica, le gusta, y por si acaso tira sal por encima del hombro
              [(2.90, dict(hi(0, 0), c='feliz', comis=(1, 1), boca=0, cab=(-4, 0, 0), cadg=(6, 0, 0), pec=(8, 0, 0), cach=(1.2, 1.0)), 's', .2)], [q for i in range(3) for q in ((3.02 + .2*i, dict(boca=10, cach=(1.0, 1.2))), (3.12 + .2*i, dict(boca=1, cach=(1.2, 1.0))))], [(3.62, dict(cach=(1, 1), boca=0, mI=mano((-.300, 1.560, .100), 'raiz', (-.2, .8, -.6), (.3, .2, -.9), 'agarra', codo=(-1, .3, .3)), c='astuto', cab=(0, 14, 6)), 's', .22), (3.74, dict(mI=mano((-.330, 1.640, -.040), 'raiz', (-.2, .4, -.9), (.3, -.6, -.6), 'agarra', codo=(-1, .4, .3))), 'a', .10), (3.92, dict(mI=mano((-.330, .800, .120), 'raiz', (.5, -.6, .1), (.6, 0, -.5), 'agarra', codo=(-1, 0, -.4))), 's', .2), (3.98, dict(salero=NADA), 'p', .01)], VUELVE(4.36, .32, c='serio', comis=(.1, .1)), late(bo), [(3.80, dict(tceja=-1, tparp=1, tcab=(-26, 0, 0)), 's', .12), (4.0, dict(tcab=(34, 0, 0), tboca=.9, tala=(.8, .8)), 'a', .08), (4.25, dict(tcab=(0, 0, 0), tboca=0, tparp=0, tceja=.4, tala=(.12, .12)))])
    BO = lambda y=0.0: 0
    R = une_k(QUIEN(), [(.72, dict(c='duda', cab=(-22, 0, 0))), (1.10, dict(cab=(-30, 0, 6), c='duda')), (1.30, dict(cab=(-34, 0, 0))), (1.46, dict(cab=(26, 0, 0), c='ay', cadg=(16, 0, 0)), 'a', .10), (1.66, dict(cab=(-8, 0, 0), cadg=(5, 0, 0), c='susto'))], [(h, dict(c='ay')), (h + .16, dict(raiz=(.06, .24, .30), gir=(10, 0, 10), pD=pata((.14, .10, .06), (.1, -.5, .8), (0, -1, -.3)), pI=pata((-.12, .16, .10), (-.1, -.5, .8), (0, -1, -.3)), **{k: AIRE[k] for k in ('mD', 'mI')}), 's', .16), (h + .36, dict(raiz=(-.08, .26, .30), gir=(10, 0, -14)), 's', .18), (h + .56, dict(raiz=(.06, .22, .30), gir=(10, 0, 10)), 's', .18), (h + .92, dict(rec(0, -.36), gir=(0, 0, 0), cad=(0, -.14, -.03), cadg=(16, 0, 0), cab=(10, 0, 0), **SUELTO), 'd', .2), (3.4, dict(c='mareo', cab=(8, 0, 10))), (3.9, dict(FIRME, c='duda'), 's', .3)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (-10, 0, 0), (-8, 0, 0))]], fx=lambda t, C: une(bom(t, bo, C, 'se_cura'), marca('se_cura', t, t0, h, (0, D), .9), sal(t, [(sal0, sal1)], (-.03, 1.58, D - .30)), palabra_('FxPuf', t, 1.47, (.45, 1.45, D - .1), .9, .35), estalla(2, t, h, (0, 1.12, D - .22), 1.1, 'se_cura', piso=False), palabra_('FxNam', t, h + .01, (-.45, 2.00, D - .3), 1.1, .7), cura(t, 2.95, C, 4, 1.1, .8), sal(t, [(3.72, 3.80)], (-.45, 1.75, -.30)), palabra_('FxPuf', t, 4.0, (-.75, 2.25, -.2), .7, .4), mareado(t, 3.0, 3.9)))

# ============================================================================== 8. Herrumbre al vuelo: la tira y va a buscarla
@atq('Cuchilla', 12, (4, 8))
def _(IM):
    h, r2 = IM; D = 3.2; t0 = desde('Cuchilla'); bo = cuenta('Cuchilla'); su = h - .16; zf = 5.6 if JUEGO else 7.0; cl = h + .34; ag = r2 + .42; zr = D + .25
    def disco_(c):
        t = c.q_t; u = lim((t - su)/(cl - su)); z = 1.05 + (zf - 1.05)*u; y = 1.12 + .10*math.sin(math.pi*u) - .52*max(0, u - .72)/.28; R0 = np.column_stack([V(0, 1, 0), V(math.sin(-26*u*1.0), 0, math.cos(-26*u)), np.cross(V(0, 1, 0), V(math.sin(-26*u), 0, math.cos(-26*u)))])
        if u >= 1: q = t - cl; w = math.exp(-5*q)*math.sin(q*48)*7; R0 = giro(155 + w, 0, 0); return V(0, .84, zf), R0, 1.0
        return V(.05*(1 - u), y, z), R0, 1.0
    CARGA = empuña((.720, 1.200, -.260), (.70, .25, -.66), (.5, 0, .6), codo=(1, 0, -.5)); SUELTA = der(.30, 1.10, .92, (.0, .1, 1), (-.9, .2, 0), 'abierta', codo=(1, -.1, -.3))
    K = une_k([(0, dict(c='serio')), (.55, dict(c='concentra')), (1.40, dict(hi(0, -.08), mD=CARGA, mI=izq(-.30, 1.15, .72, (0, .1, 1), (0, -1, 0), 'apunta'), tw=58, cad=(0, -.10, -.08), cadg=(4, 0, 0), pec=(2, 0, 0), cin=(4, 0, 0), cab=(0, 0, 0), c='enojo'), 's', .5), (su - .02, dict(tw=64)), (su, dict(cuch_=None)), (su + .01, dict(cuch_=disco_), 'p', .004), (su + .02, dict(mD=SUELTA, tw=-34, cadg=(18, 0, 0), pec=(18, 0, 0), cad=(0, -.12, .08), boca=26, c='esfuerzo'), 'a', .15), (su + .02, dict(hi(0, .16)), 'a', .2)],
              # se mira la mano... ¡mi cuchilla!
              [(2.55, dict(hi(0, .10), boca=0, c='orgullo', comis=(1, .5), mD=der(.40, 1.10, .60, (-.1, 1, .1), (-.5, 0, -1), 'suave'), mI=MI0, **POSE), 's', .3), (2.80, dict(cab=(12, 18, 0), c='alerta', comis=(0, 0))), (2.98, dict(c='susto', cab=(-10, 0, 0), boca=30, ore=((-10, 20), (-10, 20)), raiz=(0, .08, .10)), 'r', .12), (3.10, dict(raiz=(0, 0, .10), ore=((0, 0), (0, 0))))],
              [(3.32, dict(cad=(0, -.24, .06), cadg=(40, 0, 0), pec=(14, 0, 0), cin=(12, 0, 0), cab=(-6, 0, 0), c='furia', boca=20, crin=1, mD=der(.42, .58, .86, (0, -.4, 1), (-.3, -1, 0), 'garra'), mI=izq(-.42, .50, .60, (0, -.4, 1), (.3, -1, 0), 'garra'), tw=0), 's', .2)])
    # la carrera: a zancadas, con el hombro por delante
    def EXT(t, q):
        o = {}
        if 3.25 < t < ag + .02:
            z = k1(t, (3.25, .10), (r2, zr - .75, 'a'), (ag, zf - .72, 'd')); a = (t - 3.25)*TAU*2.4; k = pulso(t, 3.25, 3.40, ag - .16, ag); o = {'raiz': (0, .05*abs(math.sin(a))*k, z), '+cad': (.02*math.sin(a), 0, 0), '+tw': 16*math.sin(a)*k}
            for l, g, f in (('D', 1, 0), ('I', -1, math.pi)): s = math.sin(a + f); o['p' + l] = [(1.0, pie(.24*g, z + .02 + .44*math.cos(a + f)*k + (0 if k > .01 else .0), 10*g, 26*max(0, -math.cos(a + f))*k, .20*max(0, s)*k))]
        return o
    K = une_k(K, [(ag - .16, dict(mD=mano((0, 0, 0), 'Cuchilla', (0, 0, 1), (-1, 0, 0), 'agarra', codo=(1, 0, -.3))), 's', .2), (ag - .02, dict(cuch_=disco_)), (ag, dict(cad=(0, -.10, 0), cadg=(14, 0, 0), c='sorpresa', boca=10, crin=0)), (ag + .04, dict(hi(0, zf - .72))), (ag + .06, dict(cuch_=disco_)), (ag + .26, dict(cuch_=None, mD=empuña((.18, 1.12, .44), (-.30, .95, .05), (.6, .2, .6), codo=(.9, -.6, 0))), 's', .24), (ag + .40, dict(mI=mano((.02, .42, .02), 'Cuchilla', (.6, .4, .7), (.9, 0, -.3), 'suave', codo=(-1, -.2, .2)), c='amor', comis=(1, 1), boca=0, cab=(4, 10, 14), cadg=(4, 0, 0), cin=(4, 0, 0), pec=(6, 0, 0), cad=(0, -.04, 0)), 's', .26), (5.30, dict(cab=(6, -4, 20)), 's', .3)], VUELVE(5.86, .34, 0, zf - .72, c='serio', comis=(.1, .1)), late(bo), late([3.0]) if False else [], TI_VUELA(3.3, 1.1, .16), TI_FELIZ(5.0, .7))
    R = une_k(QUIEN(), [(1.5, dict(c='susto'))], [(h, dict(c='ay')), (h + .55, dict(raiz=(0, 0, -.20), gir=(0, 360, 0), pD=pie(.10, -.26, 366, 16), pI=pie(-.10, -.16, 354, 16)), 'd', .5), (2.75, dict(c='mareo', cab=(4, 0, 8))), (3.3, dict(c='duda', cab=(0, 0, 0))), (3.65, dict(c='susto', mD=mano((.12, 1.0, .50), 'raiz', (0, 1, .2), (0, 0, 1), 'plana'), mI=mano((-.12, 1.0, .50), 'raiz', (0, 1, .2), (0, 0, 1), 'plana')), 's', .15)], vuela(r2, -.25, .9, .85, .75, x=0, x1=-1.15, gx=-90, gy=360, gz=-40, g0=(0, 360, 0), resbala=.3, plato=False))
    return dict(D=D, K=K, R=[R], extra=EXT, hit=[[toque(h, (0, 40, 0), (0, 24, 0)), toque(r2, (-30, 0, 0), (-10, 0, 0))]], est=[(su + .02, cl, 'C', 1)], fx=lambda t, C: une(bom(t, bo, C, 'danio'), franja('danio', t, t0, h, (0, .8), (0, zf - .1), .80), estalla(1, t, h, (0, 1.0, D - .05), 1.1, piso=False), palabra_('FxFiu', t, h - .12, (-.6, 1.75, 1.9), .95, .45), palabra_('FxTajo2', t, h + .02, (.05, 1.75, D), 1.0, .5), palabra_('FxClonc', t, cl, (0, 1.85, zf - 1.1), .9, .5), terrones(t, cl, (0, .05, zf), 5, .8, 2.2, .7), palabra_('FxAlerta', t, 2.98, (-.05, 2.35, .2), 1.4, .45, gy=GY), franja('danio', t, 3.05, r2, (0, .8), (0, zf - .5), .80), estalla(0, t, r2, (0, .95, zr - .1), 1.3, piso=False), palabra_('FxCrash', t, r2 + .01, (.1, 2.0, zr), 1.0, .6), onda('danio', t, r2, 0, zr, 1.3), corazones_(t, ag + .45, (.05, 1.75, zf - .6), .9, 4, .4), mareado(t, r2 + 1.2, 5.9, p=(0, 1.12, .28), r=.18)))

# ============================================================================== 9. red de trapos: enreda
@atq('Red', 9, (4,))
def _(IM):
    h = IM[0]; D = 3.2; t0 = desde('Red'); bo = cuenta('Red'); so = h - .30
    def gira(c):
        t = c.q_t; a = -TAU*(t - .45)*(1.5 + .9*lim((t - .5)/1.0)); p = c.punto('ManoI', (0, .02, 0)); return p + V(.42*math.cos(a), .16 + .06*math.sin(a), .42*math.sin(a)), giro(0, math.degrees(-a), 30), 1.0
    def vuelo_(c): u = lim((c.q_t - so)/(h - so)); a = V(-.30, 1.75, .80); b = V(0, 1.10, D); return a + (b - a)*u + Y*.45*math.sin(math.pi*u), giro(400*u, 300*u, 0), 1 + .4*u
    ALTA = mano((-.420, 1.700, .200), 'raiz', (-.1, .9, .3), (.6, 0, .6), 'puno', codo=(-1, .2, .1))
    K = une_k([(0, dict(c='serio')), (.22, dict(mI=mano((-.340, .800, .100), 'raiz', (.5, -.6, .1), (.6, 0, -.5), 'agarra', codo=(-1, 0, -.4)), c='astuto', comis=(.9, .3)), 's', .2), (.26, dict(redb=lugar('ManoI', (0, -.06, 0))), 'p', .01), (.52, dict(mI=ALTA, redb=gira, cadg=(4, 0, 0), pec=(2, 0, 0), cin=(4, 0, 0), cad=(0, -.06, -.04)), 's', .28), (so - .14, dict(mI=mano((-.480, 1.620, -.120), 'raiz', (-.2, .6, -.7), (.6, .4, 0), 'puno', codo=(-1, .3, 0)), tw=-34, c='concentra', redb=gira), 's', .2), (so, dict(redb=gira)), (so + .01, dict(redb=vuelo_), 'p', .004), (so + .02, dict(hi(0, .16), mI=izq(-.24, 1.30, .92, (0, .1, 1), (0, -1, 0), 'abierta', codo=(-1, -.1, -.3)), tw=30, cadg=(16, 0, 0), pec=(16, 0, 0), cad=(0, -.12, .06), boca=20, c='esfuerzo'), 'a', .14), (h, dict(redb=vuelo_)), (h + .01, dict(redb=NADA), 'p', .004), (h, dict(reda=piso_(0, D, 0, .62, s=.55)), 'p', .01), (h + .16, dict(reda=piso_(0, D, 25, .40, s=1.12)), 'd', .15), (h + .30, dict(reda=piso_(0, D, 25, .0, s=1.12)), 'a', .13), (h + .10, dict(boca=0, c='feliz', comis=(1, 1)))], risa_(h + .3, .8),
              # la horda gana: le enseña los colmillos y se lo muestra a Tizón
              [(2.75, dict(hi(0, 0), mI=mano((-.360, 1.400, .420), 'raiz', (0, 1, .1), (.8, 0, .6), 'pulgar', codo=(-1, -.5, -.1)), mD=HOMBRO_, tw=0, cadg=(4, 0, 0), cin=(4, 0, 0), pec=(4, 0, 0), cad=(0, -.05, -.02), cab=(-6, -28, 10), c='orgullo', comis=(1, .6)), 's', .34)], VUELVE(4.20, .36, c='serio', comis=(.1, .1)), late(bo), TI_FELIZ(2.7, 1.2), [(2.72, dict(tala=(.9, .9), ti=(.05, 0, 0, 0)), 's', .1), (2.92, dict(ti=(0, 0, 0, 0)), 'a', .1), (3.1, dict(ti=(.05, 0, 0, 0)), 's', .1), (3.3, dict(ti=(0, 0, 0, 0)), 'a', .1), (3.9, dict(tala=(.12, .12)))])
    lucha = [q for i in range(5) for q in ((2.55 + .30*i, dict(tw=24, cab=(6, 20, 0), cadg=(8, 0, 6)), 's', .13), (2.70 + .30*i, dict(tw=-24, cab=(6, -20, 0), cadg=(8, 0, -6)), 's', .13))]
    R = une_k(QUIEN(), [(.8, dict(c='duda', cab=(-18, 0, 0))), (1.72, dict(c='susto', cab=(-30, 0, 0)))], [(h, dict(c='ay')), (h + .24, dict(cad=(0, -.16, 0), cadg=(14, 0, 0), pec=(12, 0, 0), cab=(16, 0, 0), mD=mano((.16, .78, .22), 'raiz', (-.3, .8, .4), (-1, 0, 0), 'puno'), mI=mano((-.16, .78, .22), 'raiz', (.3, .8, .4), (1, 0, 0), 'puno'), pD=pie(.08, -.02, 20), pI=pie(-.08, .02, -20)), 'd', .2), (2.45, dict(c='susto'))], lucha, [(4.1, dict(tw=0, cab=(-10, 0, 0), cadg=(8, 0, 0), c='duda'), 's', .2)])
    return dict(D=D, K=K, R=[R], hit=[[toque(h, (16, 0, 0), (12, 0, 0), cad=(0, -.05, 0))]], fx=lambda t, C: une(bom(t, bo, C, 'enredado'), marca('enredado', t, t0, h, (0, D), 1.0), estalla(3, t, h + .02, (0, 1.05, D - .1), 1.0, 'enredado', piso=False), onda('enredado', t, h + .28, 0, D, 1.2), palabra_('FxPlaf', t, h + .02, (-.2, 1.85, D), 1.05)))

# ------------------------------------------------------------------------------ armar
def _cintas(est, t):
    """Qué deja estela y cuándo: el filo de Herrumbre (C), con el color de la cinta k."""
    P = dict(C=(('Cuchilla', (0, .42, .14)), ('Cuchilla', (0, .97, .15))), M=(('Mazo', (0, .20, 0)), ('Mazo', (0, .34, 0)))); o = []
    for a, b, q, k in est:
        f = pulso(t, a, a + .04, b, b + .10)
        if f > .02: o.append(dict(k=k, a=P[q][0], b=P[q][1], dura=.13, f=f))
    return tuple(o)
def clips(solo=None):
    try: import carronera_ataques2          # noqa: suma los otros a ATQ
    except ModuleNotFoundError: pass
    out = []
    for a in TB.ATAQUES:
        n = a['clip']
        if n not in ATQ or (solo and n not in solo): continue
        T, f = ATQ[n]; d = f(IMP[n]); hay = d.get('hay') or ((0, d['D'], 180),); est = d.get('est', ()); ex = d.get('extra'); X_ = (lambda t, q, est=est, ex=ex: dict((ex(t, q) if ex else None) or {}, estelas=_cintas(est, t))); pose = actuar(L, d['K'], X_, d.get('fx'), d.get('base'), pestañea=d.get('pest', ())); BR = d.get('baseR') or [None]*len(hay); XR = d.get('extraR') or [None]*len(hay)
        out.append(Clip(n, T, pose, [(actuar(Q, k, XR[i], None, BR[i], golpes=d['hit'][i]), g) for i, (k, g) in enumerate(zip(d['R'], hay))]))
    return out
