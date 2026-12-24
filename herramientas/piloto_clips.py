"""Clips del Halcón Piloto: esperas con personalidad, maneras de moverse y reacciones. Los ataques están en piloto_ataques.py.

La historia: el as del campamento. En el aire no se despeina; en el piso camina como pato y se cae de la vanidad. No soporta perder una pluma.
Su copiloto es Hélice, una libélula convencida de que es un helicóptero. Guarda el avioncito de papel con el que soñaba volar cuando era polluelo,
y a escondidas le enseña a volar al Cabo Cascarón.
"""
import math
import numpy as np
from aereo import *
import marcial
from marcial import mano
import piloto_cuerpo as L, piloto as PI
from piloto_cuerpo import COMBATE, CALMA, PUESTA, NADA, NADAP
from piloto_fx import *
from piloto_ataques import (hal, pies, une_k, combate, calma, grito, asusta, despega, aterriza, destellito, PLEG, COLG, TREN, GARR, QUIETO, G_, COMB, VA, cintas, NADA_)

CLIPS, MARCAS = {}, {}
def clip(nombre, T, marcas=(), base=None):
    def dec(f): CLIPS[nombre] = (T, f, base); MARCAS[nombre] = tuple(marcas); return f
    return dec
W0 = dict(ALAS['plegada'], barre=-17); W_ = dict(ala=W0, mD=None, mI=None)
class Gesto(tuple): pass
def gesto(p, d, n=(0, .2, 1), codo=(1, -.5, -.2), des=.16, en='raiz'):
    """El ala como un brazo: p = la muñeca, d = hacia dónde apuntan las plumas (la punta queda a .62), n = la cara que mira. Escrito para el ala D."""
    return Gesto((mano(p, en, d, n, codo=codo), des))
def _otro(g):
    q = dict(g[0]); f = lambda v: None if v is None else (-v[0], v[1], v[2])
    if q['en'] != 'mundo': q.update(p=f(q['p']), d=f(q['d']), n=f(q['n']), codo=f(q['codo']))
    return q
def alas(D=None, I=None):
    """Una postura o un gesto distinto para cada ala; lo que no se nombra queda plegado."""
    o = {k: [v, v] for k, v in W0.items()}; m = {}
    for j, q in enumerate((D, I)):
        if isinstance(q, Gesto): m['mD' if j == 0 else 'mI'] = q[0] if j == 0 else _otro(q); q = dict(des=q[1], barre=0)
        for k, v in (q or {}).items(): o[k][j] = v
    return dict(ala={k: tuple(v) for k, v in o.items()}, mD=m.get('mD'), mI=m.get('mI'))
def ambas(g): return alas(g, g)
PECHO_ = gesto((.42, .70, .17), (-1, .03, .12)); VENIA = gesto((.51, .92, .18), (-.62, .60, .10)); BOCA = gesto((.38, .84, .28), (-.78, .50, .05)); ALTO = gesto((.42, .98, .26), (-.25, .85, .30)); LENTE = gesto((.47, .92, .20), (-.85, .42, .14))
BAJO = gesto((.36, .60, .28), (-.25, -.25, .95), (0, 1, .2)); ABRAZO = gesto((.36, .72, .24), (-1, -.05, .08)); PEINA = gesto((.44, 1.06, .05), (-.72, .62, .05)); SOST = gesto((.42, .64, .24), (-.72, .24, .62), (0, 1, -.3)); CADERA = gesto((.44, .60, .05), (-.9, -.16, .35), codo=(1, .1, -.6))
ATRAS = gesto((.46, 1.00, -.06), (-.12, .95, .06)); LANZA = gesto((.34, .98, .36), (-.18, .22, .95), (0, 1, -.3)); VISOR = gesto((.44, 1.04, .22), (-.78, .55, .12)); BOLSILLO = gesto((.40, .74, .18), (-.95, -.10, .10))
def piso_(x, z, yaw=0, y=0, g=None, s=1.22, arco=0.0): return lugar('piso', (x, y, z), g or (0, yaw, 0), s, arco=arco)
def firme(t0, t1): return [(t0, dict(palD=(8, 0), palI=(8, 0))), (t0 + .10, dict(palD=(80, 70), pel=(.012, -8, 0, 0)), 'r', .1), (t1, dict(palD=(80, 70))), (t1 + .12, dict(palD=(0, 0), pel=(0, 0, 0, 0)), 's', .12)]
def brinca(t, *K, d=.06):
    """Como miran las aves: la cabeza queda clavada y salta de golpe al punto siguiente."""
    v = np.array(K[0][1], float)
    for a, b in zip(K, K[1:]):
        if t >= b[0]: u = lim((t - b[0])/d); u = u*u*(3 - 2*u); v = np.array(a[1], float)*(1 - u) + np.array(b[1], float)*u
    return v

# ============================================================================== estar y moverse
@clip('Idle_loop', 5.2)
def _(M):
    def ex(t, q):
        a = TAU*t/5.2; r = TAU*t/2.6; c = brinca(t, (0, (0, 0, 0)), (.80, (2, 32, 0)), (1.35, (6, 36, 12)), (1.95, (0, -8, 0)), (2.70, (-4, -40, 0)), (3.25, (4, -34, -14)), (3.9, (0, 0, 0))); m = brinca(t, (0, (0, 0)), (.74, (18, 2)), (.95, (0, 0)), (1.90, (-16, 0)), (2.1, (0, 0)), (2.62, (-20, 0)), (2.85, (0, 0)), (3.84, (12, 0)), (4.05, (0, 0)), d=.04)
        s = campana(t, 4.42, .30); co = pulso(t, 4.30, 4.36, 4.52, 4.66)*math.sin((t - 4.3)*52)          # acomoda las alas
        return {'+cab': tuple(c), 'mira': tuple(m), 'ala': None, '+des': .16*s, '+alza': 10*s + 5*co, '+barre': 3*math.sin(r) + 8*s, '+cola': (2.5*math.sin(r), 6*math.sin(a), 0) if s < .02 else (2.5*math.sin(r) - 6*s, 6*math.sin(a) + 9*co, 0), '+abanico': .18*s, '+aire': .9*math.sin(r), '+cad': (.012*math.sin(a), .004*math.sin(r) + .010*s, 0), '+cadg': (0, 0, 1.8*math.sin(a)), '+pec': (-1.4*math.sin(r) - 5*s, 0, -1.4*math.sin(a)),
                'hcab': (4*math.sin(r), 38*pulso(t, 1.5, 1.62, 2.4, 2.52) - 34*pulso(t, 3.2, 3.32, 4.0, 4.12), 0), 'helb': .8*pulso(t, 2.1, 2.2, 2.7, 2.85), 'hel': (.012*pulso(t, 2.1, 2.2, 2.7, 2.85), 0, 0, 6*math.sin(a)), 'gar': .10 + .06*math.sin(r)}
    return dict(K=[(0, dict(c='orgullo'))], extra=lambda t, q: {k: v for k, v in ex(t, q).items() if v is not None}, vive=0, pest=(.80, 1.95, 3.9, 4.9))

@clip('Guardia_loop', 1.2, base=dict(COMB, ala=dict(ALAS['jarra'], alza=34, barre=6), cola=(16, 0, 0), abanico=.3))
def _(M):
    def ex(t, q): a = TAU*t/.6; b = TAU*t/1.2; s = abs(math.sin(a/2)); return {'raiz': (0, .016*s, 0), '+cad': (.010*math.sin(b), -.045 - .018*(1 - s), 0), '+cadg': (7, 0, 2*math.sin(b)), '+alza': 6*math.sin(a), '+quiebra': 6*math.sin(a - .8), '+tw': 4*math.sin(b), '+aire': .6*math.sin(b), '+cab': (1.5*math.sin(a) - 4, 0, 0), 'helb': 1.0, 'hel': (.03 + .01*math.sin(b), 0, 0, 0), 'pD': [(1.0, pie(.125, .070, 12))], 'pI': [(1.0, pie(-.125, -.060, -20))], 'hudg': 5 + 3*math.sin(b)}
    return dict(K=[(0, {})], extra=ex, vive=0)

def _paso(t, T, f, L_, h, x, yaw, st=.6, z0=0.0, tar=(24, 58)):
    u = (t/T + f) % 1.0
    if u < st: v = u/st; return pie(x, z0 + L_*(.5 - v), yaw, 0, tar=26 + 26*v)
    v = (u - st)/(1 - st); return pie(x, z0 - L_*.5 + L_*(v*v*(3 - 2*v)), yaw, h*math.sin(math.pi*v)**.8, tar=52 - 26*v + 26*math.sin(math.pi*v), punta=38*math.sin(math.pi*v)**1.2)
@clip('Caminar_loop', .92)
def _(M):
    T = .92
    def ex(t, q):
        a = TAU*t/T; v = (2*t/T) % 1.0; cz = (.035 - .07*v/.62) if v < .62 else (-.035 + .07*suave((v - .62)/.38))          # la cabeza se queda atrás y después se adelanta de golpe
        u = lambda f: (t/T + f) % 1.0; g = lambda f: .55*math.sin(math.pi*lim((u(f) - .6)/.4))
        return {'pD': [(1.0, _paso(t, T, 0, .30, .085, .070, 20))], 'pI': [(1.0, _paso(t, T, .5, .30, .085, -.070, -20))], 'gar': (g(0), g(.5)), '+cad': (.034*math.sin(a + .3), -.012*math.cos(2*a + .5), 0), '+cadg': (2, 0, 9*math.sin(a + .3)), '+pec': (-5, 0, -7*math.sin(a + .3)), 'tw': -10*math.cos(a - .25), 'cabp': (0, 0, cz), '+barre': 5*math.sin(2*a), '+alza': 3 + 3*math.sin(2*a + 1), '+des': .05, 'cola': (22, 15*math.sin(a - .4), 0), 'hel': (0, 0, 0, 9*math.sin(a - .5)), 'hcab': (6*math.sin(2*a), 0, 0)}
    return dict(K=[(0, dict(c='orgullo', cab=(-5, 0, 0)))], extra=ex, vive=0, pest=(.42,))
@clip('Correr_loop', .48)
def _(M):
    T = .48
    def ex(t, q): a = TAU*t/T; return {'pD': [(1.0, _paso(t, T, 0, .46, .13, .062, 10, .42, .02))], 'pI': [(1.0, _paso(t, T, .5, .46, .13, -.062, -10, .42, .02))], 'gar': (.35, .35), 'raiz': (0, .030*abs(math.sin(a)), 0), '+cad': (.026*math.sin(a + .3), -.02, 0), '+cadg': (20, 0, 10*math.sin(a + .3)), '+pec': (6, 0, -8*math.sin(a + .3)), 'tw': -14*math.cos(a - .25), 'alza': (44 + 26*math.sin(a), 44 - 26*math.sin(a)), 'quiebra': -14, '+cab': (-8 + 5*math.sin(2*a), 0, 6*math.sin(a)), 'cola': (4, 12*math.sin(a), 0), 'abanico': .4, 'hel': (.02*abs(math.sin(a)), -20, 0, 0), 'helb': .5, 'boca': 9 + 5*math.sin(2*a), 'lengua': .3}
    return dict(K=[(0, dict(c='concentra', ala=dict(ALAS['copa'], des=.62, barre=2)))], extra=ex, vive=0)

@clip('Despegue', 1.3, (.42,))
def _(M):
    y = lambda t: k1(t, (.42, 0), (.70, .62, 'l'), (1.05, 1.12, 'd'), (1.3, 1.20)); return dict(K=une_k(despega(.42, 5), [(.10, dict(c='concentra', cab=(-14, 0, 0))), (.95, dict(ala='planeo', gir=(-10, 0, 0), abanico=.35, cola=(10, 0, 0), **COLG), 's', .3)], asusta(.4, 1.3)), extra=lambda t, q: {'raiz': (0, y(t), 0)} if t >= .42 else None, fx=lambda t, C: une(suelo(0, t, .43, 0, 0, .9), plumones(t, .44, (0, .5, 0), (0, 3), .4, 1.1)), est=())
def _vuela(T, hz, gir=78, a=1.0, y=1.0, c='concentra', **k):
    v = dict(gir=(gir, 0, 0), raiz=(0, y, 0), nivel=1, cola=(3, 0, 0), abanico=.10, bate=a, hz=hz, viento=6.0, helb=1.0, **PLEG); v.update(dict(ala='planeo')); v.update(k); return dict(COMB, **v) if c == 'COMB' else dict(v, c=c)
@clip('Aleteo_loop', .50, base=_vuela(.5, 4))
def _(M): return dict(K=[(0, {})], extra=lambda t, q: {'+cad': (0, .012*math.sin(TAU*t*4 + 1), 0), '+cab': (-4 + 2*math.sin(TAU*t*4), 0, 0), 'hel': (0, 14, 0, 0)}, vive=0)
@clip('Planeo_loop', 3.6, base=_vuela(3.6, 0, 82, 0.0, 1.05, 'sereno', up=(30, 30), lo=(30, 30)))
def _(M):
    def ex(t, q): a = TAU*t/3.6; b = 9*math.sin(a); return {'rol': b, 'raiz': (.10*math.sin(a - .6), 1.05 + .04*math.sin(2*a), 0), '+gir': (3*math.sin(2*a), -5*math.sin(a - .4), 0), '+dedos': .25*math.sin(a*3), '+tuerce': (4*math.sin(a), -4*math.sin(a)), '+flexa': 4 + 3*math.sin(2*a), 'cola': (3 + 2*math.sin(2*a), 5*math.sin(a), 12*math.sin(a)), 'abanico': .16 + .08*math.sin(a), '+cab': (-2, 10*math.sin(a + .5), 5*math.sin(a)), 'hel': (0, 18, 0, 8*math.sin(a)), 'hcab': (0, 20*math.sin(a*2), 0)}
    return dict(K=[(0, dict(c='orgullo'))], extra=ex, vive=.6, pest=(1.2, 2.9))
@clip('Suspendido_loop', .80, base=_vuela(.8, 5, 4, .92, 1.0, 'COMB', viento=.6, cola=(-6, 0, 0), abanico=.55, **{k: v for k, v in TREN.items()}))
def _(M):
    def ex(t, q): a = TAU*t/.8; return {'raiz': (.02*math.sin(a), 1.0 + .015*math.sin(2*a), 0), '+gir': (2*math.sin(a), 0, 2*math.sin(a)), 'cola': (-6 + 5*math.sin(TAU*5*t), 0, 0), 'pD': [(1.0, pata((.10, .11 + .01*math.sin(a), .10), (0, -.35, 1), (0, -1, -.2), rod=(.1, .5, 1)))], 'pI': [(1.0, pata((-.10, .11 - .01*math.sin(a), .08), (0, -.35, 1), (0, -1, -.2), rod=(-.1, .5, 1)))], 'gar': .22}
    return dict(K=[(0, {})], extra=ex, vive=0)
@clip('Picada_loop', .60, base=_vuela(.6, 0, 142, 0.0, 1.3, 'COMB', ala='gota', viento=11.0, gar=.95, abanico=0, hudg=9))
def _(M):
    def ex(t, q): a = TAU*t/.6; return {'raiz': (.006*math.sin(a*5), 1.3 + .006*math.sin(a*7), 0), '+gir': (1.2*math.sin(a*3), 0, 1.5*math.sin(a*4)), '+quiebra': 2.5*math.sin(a*6), '+cab': (40, 0, 0), 'hel': (0, 34, 0, 8*math.sin(a*4)), 'hcab': (-26, 0, 0)}
    return dict(K=[(0, {})], extra=ex, vive=0, fx=lambda t, C: rafaga(t + 5, 0, 99, (0, 1.2, 1.2), (0, 3.2, -.6), .8, .34, .34, 1/.6))
@clip('Aterrizaje', 1.5, (.72,), base=dict(raiz=(0, 1.2, 0), ala='planeo', bate=.9, hz=5, gir=(-10, 0, 0), abanico=.35, cola=(10, 0, 0), c='concentra', helb=1.0, **COLG))
def _(M):
    y = lambda t: k1(t, (0, 1.2), (.30, .95, 's'), (.72, 0, 's')); return dict(K=une_k([(0, dict(hz=5))], aterriza(.72), [(.72, dict(raiz=(0, 0, 0)), 'l', .01), (.82, dict(c='dolor')), (1.10, dict(c='orgullo')), (.8, dict(helb=1)), (1.0, dict(helb=0))]), extra=lambda t, q: {'raiz': (0, y(t), 0)} if t < .72 else None, fx=lambda t, C: suelo(0, t, .73, 0, 0, .8))

# ============================================================================== esperas y encuentros
@clip('Te_vio', 2.9, (.40, .96, 1.36))
def _(M):
    K = une_k([(0, dict(c='orgullo', cab=(0, 30, 0)), 'l'), (.38, dict(cab=(0, 30, 0))), (.44, dict(cab=(0, 0, 0), c='alerta'), 'd', .06), (.70, dict(cab=(4, 0, 16)), 's', .08), (.90, dict(cab=(0, 0, 0), c='enojo'), 's', .08), (.80, alas(VISOR), 's', .18), (.96, alas(LENTE), 'a', .10), (.98, dict(cab=(14, 0, 0)), 'a', .08)], combate(.84, .14), [(1.10, dict(cab=(-4, 0, 0), hudg=8), 's', .12), (1.22, dict(cad=(0, -.13, -.02), cadg=(16, 0, 0), ala=dict(ALAS['arriba'], alza=30)), 's', .22), (1.36, dict(cad=(0, .02, 0), cadg=(-8, 0, 0), pec=(-10, 0, 0), ala=dict(ALAS['imponente'], barre=44, dedos=1), abanico=1, cola=(0, 0, 0), cab=(6, 0, 0)), 'a', .13), (1.52, dict(ala=dict(ALAS['imponente'], barre=34)), 'd', .14), (2.10, dict(ala=dict(ALAS['imponente'], barre=38))), (2.60, dict(ala=dict(ALAS['jarra'], alza=34, barre=6), cad=(0, -.045, 0), cadg=(7, 0, 0), pec=(-4, 0, 0), cola=(16, 0, 0), abanico=.3, cab=(-4, 0, 0)), 's', .4)], grito(1.36, 30, .5), asusta(.40, 2.8), [(.46, dict(hel=(.10, 0, 0, 0)), 'd', .08), (.80, dict(hel=(.03, 0, 0, 0)))])
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, .42, (.02, 1.66, .10), 1.3, .5, gy=-20), destellito(0, t, 1.02, (.10, 1.24, .26), 1.6), suelo(0, t, 1.38, 0, 0, 1.2), rafaga(t, 1.34, 1.70, (0, .8, .3), (0, .9, 2.2), .9, .5, .4, 2.6), plumones(t, 1.38, (0, .9, 0), (0, 4), .5, 1.4)))

@clip('Saludo', 3.0, (.42, 1.02))
def _(M):
    K = une_k([(.05, dict(c='serio')), (.30, dict(pD=pie(.150, 0, 8, .03), cad=(0, -.03, 0)), 's', .2), (.42, dict(pD=pie(.060, .02, 14), pI=pie(-.060, .02, -14), cad=(0, .0, 0), cadg=(0, 0, 0), pec=(-8, 0, 0), cab=(-6, 0, 0)), 'a', .10), (1.02, alas(VENIA), 'r', .30), (2.20, alas(VENIA)), (1.10, dict(c='orgullo')), (2.42, alas(gesto((.52, .96, .36), (-.10, .55, .85))), 'd', .16), (2.80, dict(W_, cab=(0, 0, 0), pec=G_['pec'], cadg=G_['cadg'], **{k: v for k, v in L.GUARDIA.items() if k in ('pD', 'pI')}), 's', .3), (1.6, dict(comis=(.3, .8), c='astuto')), (1.72, dict(parp=(0, 1)), 'l', .05), (1.90, dict(parp=(0, 1))), (1.98, dict(parp=(0, 0)), 'l', .06), (2.7, dict(comis=(0, 0), c='orgullo'))], [(.95, dict(helb=1, hel=(.05, 0, 0, 0)), 's', .1), (1.05, dict(hcab=(-20, 0, 0), helf=1)), (2.3, dict(helb=1, hel=(.05, 0, 0, 0), helf=1)), (2.5, dict(helb=0, hel=(0, 0, 0, 0), hcab=(0, 0, 0), helf=0))])
    return dict(K=K, fx=lambda t, C: une(destellito(0, t, 1.12, (.16, 1.26, .30), 1.5), destellito(1, t, 1.76, (-.14, 1.12, .30), 1.0)), pest=(2.6,))

def _ruta(pts, **k): return Ruta(pts, **k)
AV_P = lambda s=1.0: lugar('Cabeza', (0, .975, .315), (4, 0, 0), s)
@clip('Avioncito', 9.0, (3.02, 5.62, 6.30))
def _(M):
    t0, t1 = 3.02, 5.62; NARIZ = V(0, 1.085, .20)
    R = Ruta([(t0, (.26, 1.36, .62)), (3.35, (.30, 1.55, 1.20)), (3.75, (.95, 1.85, 1.25)), (4.20, (1.10, 1.62, .10)), (4.60, (.10, 1.78, -.62)), (5.0, (-.72, 1.60, -.10)), (5.35, (-.42, 1.38, .52)), (t1, (0, 1.24, .40))], v0=(0, 1.6, 2.6))
    def vuelo(c):
        t = c.q_t; p = R.en(t); v = uni(R.vel(t)); x = uni(np.cross(Y, v)); rol = math.radians(float(np.interp(t, R.ts, R.rol))); return p, np.column_stack([x, np.cross(v, x), v]) @ rz(-rol), 1.35
    AL = lambda s=1.35: lugar('Cabeza', (.0, 1.135, .205), (-58, 0, 0), s)          # clavado entre los ojos
    ALA = lambda g=(0, 0, 0), s=1.35: lugar('raiz', (0, .845, .56), g, s)
    mir = lambda t, c: brinca(t, (0, (0, 0)), (.1, (0, 0)))
    def ex(t, q):
        if t0 + .1 < t < t1 - .05: p = R.en(t); d = p - V(0, 1.07, 0); ya = math.degrees(math.atan2(d[0], abs(d[2]) + .5 if d[2] < 0 else d[2] + .001)); return {'+cab': (-math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]) + .35))*.8, lim(ya, -82, 82), 0)}
        return None
    K = une_k([(.05, dict(c='serio', cab=(0, 0, 0))), (.45, dict(cab=(0, 42, 0), c='alerta'), 's', .07), (.80, dict(cab=(0, -42, 0)), 's', .07), (1.12, dict(cab=(0, 0, 0), c='sereno'), 's', .10)], [(1.30, alas(BOLSILLO), 's', .24), (1.42, dict(cab=(34, 20, 0)), 's', .14), (1.46, dict(avion=lugar('raiz', (.08, .74, .16), (0, 0, 60), .02)), 'l', .01), (1.74, dict(avion=ALA((-10, 0, 0))), 's', .26), (1.74, dict(ambas(SOST), cab=(22, 0, 0), c='tierno'), 's', .28)],
              [(2.0, dict(c='emocion', agua=0)), (2.30, dict(avion=ALA((-10, 0, 8)), cab=(20, 0, 8))), (2.52, dict(avion=ALA((-10, 0, -8)))), (2.60, dict(ambas(SOST))), (2.84, dict(avion=lugar('raiz', (.36, 1.44, .02), (-14, 0, 0), 1.35)), 's', .22), (2.84, alas(ATRAS), 's', .22), (2.84, dict(cab=(-8, 0, 0), c='concentra', cad=(0, -.10, -.04), tw=16), 's', .20), (t0, dict(avion=vuelo, cad=(0, 0, .04), tw=-20), 'a', .12), (t0 + .04, alas(LANZA), 'a', .14), (t0 + .30, dict(c='feliz', tw=0, cad=G_['cad'])), (3.7, dict(ambas(ABRAZO), c='emocion', agua=0), 's', .4), (4.4, dict(boca=10)), (5.2, dict(boca=4)), (t1 - .02, dict(avion=vuelo), 'l', None), (t1, dict(avion=AL()), 'l', .02)],
              [(t1 + .02, dict(cab=(-16, 0, 0), c='susto', boca=0), 'd', .05), (t1 + .06, alas(dict(des=.72, alza=20, barre=26, dedos=.8), dict(des=.72, alza=20, barre=26, dedos=.8)), 'd', .08), (t1 + .50, alas(dict(des=.72, alza=16, barre=22, dedos=.8), dict(des=.72, alza=16, barre=22, dedos=.8))), (6.24, ambas(CADERA), 's', .24), (t1 + .14, dict(cab=(0, 0, 0))), (t1 + .20, dict(mira=((-20, 14), (20, 14)))), (t1 + .55, dict(mira=((-20, 14), (20, 14)))), (6.30, dict(c='feliz', mira=(0, 0), cab=(4, 0, 10)), 's', .14), (6.40, dict(boca=16)), (6.6, dict(boca=4)), (6.8, dict(boca=16)), (7.0, dict(boca=0)), (7.10, ambas(LENTE), 's', .26), (7.12, dict(avion=AL()), 's', .1), (7.40, dict(avion=lugar('Torax', (0, .79, .235), (-84, 0, 0), 1.25)), 's', .26), (7.42, dict(ambas(ABRAZO), cab=(24, 0, 12), c='sereno'), 's', .28), (8.0, dict(cab=(26, 0, -6))), (8.40, dict(avion=lugar('Torax', (.06, .70, .10), (-90, 0, 0), .02)), 's', .2), (8.42, dict(avion=NADA), 'l', .02), (8.44, dict(cab=(0, 40, 0), c='alerta'), 's', .07), (8.70, dict(W_, cab=(0, 0, 0), c='serio'), 's', .22)],
              [(t0 + .1, dict(helb=1, helf=1)), (5.6, dict(helb=1)), (5.9, dict(helb=0)), (8.3, dict(helf=0))])
    return dict(K=K, extra=ex, fx=lambda t, C: une(destellito(0, t, 1.78, (.12, 1.02, .46), 1.6), palabra_('FxToc', t, t1, (.20, 1.52, .32), .75, .4, gy=-20), rubor(t, 7.3, 8.5, 1.1), corazones(t, 6.35, 1.3, (0, 1.45, .12), 4, .30), palabra_('FxAlerta', t, 8.44, (.02, 1.56, .10), .8, .3, gy=-20)), pest=(1.3, 5.9))

@clip('Leccion_de_vuelo', 10.4, (3.30, 5.98, 7.30, 8.10))
def _(M):
    P0 = V(.02, 0, .92); Pz = lambda y=0, yaw=180, g=None, s=1.22: piso_(P0[0], P0[2], yaw, y, g, s); arriba = dict(ALAS['arriba'], alza=58); abajo = dict(ALAS['abajo'], alza=-44)
    CAS = lambda y=0.0, s=1.15: lugar('Casco', (0, 1.262 + y, .02), (0, 0, 0), s)
    def cae1(c): t = c.q_t; u = lim((t - 2.92)/.40); return V(P0[0], .30*4*u*(1 - u), P0[2] - .16*u), giro(80*u**2, 180, 0), 1.22
    def vuela1(c):
        t = c.q_t; u = lim((t - 5.98)/1.32); w = suave(u); y = .02 + .95*w + .10*math.sin(t*17)*(1 - w*.6); return V(P0[0] + .16*math.sin(t*5)*(1 - u), y, P0[2] - .05*w), giro(-14 + 8*math.sin(t*13), 180, 12*math.sin(t*9)), 1.22
    def alcabo(c):
        t = c.q_t; u = lim((t - 7.30)/.80); a = V(P0[0], .97, P0[2] - .05); R_, f = c.espacio('Casco'); b = f((0, 1.262, .02)); w = suave(u); return a*(1 - w) + b*w + Y*.34*4*u*(1 - u), giro(-10, 180 - 180*w, 14*math.sin(t*12)*(1 - u)), 1.22 - .07*w
    K = une_k([(0, dict(pollo=Pz()), 'l'), (.05, dict(c='serio', cab=(24, 0, 0))), (.55, dict(cab=(24, 0, 0)))], [(.90, dict(ala=arriba, cab=(20, 0, 0), cad=(0, -.02, 0)), 's', .3), (1.12, dict(ala=abajo, cad=(0, -.07, 0)), 's', .2), (1.40, dict(ala=arriba, cad=(0, -.02, 0)), 's', .26), (1.62, dict(ala=abajo, cad=(0, -.07, 0)), 's', .2), (2.0, dict(alas(CADERA, CADERA), cad=G_['cad'], c='orgullo'), 's', .3), (2.8, dict(alas(CADERA, CADERA))), (2.2, dict(cab=(28, 0, 10))), (2.9, dict(c='alerta', cab=(26, 0, 0))), (3.32, dict(c='dolor', cab=(20, 0, 14)), 'd', .08), (3.40, alas(None, LENTE), 's', .22), (3.75, dict(cab=(26, 0, 0), c='tierno')), (4.0, W_, 's', .3)],
              [(4.55, dict(raiz=(0, 0, .26), cad=(0, -.17, 0), cadg=(24, 0, 0), cab=(18, 0, 0), **pies(0, .26)), 's', .4), (4.72, alas(gesto((.40, .74, .56), (-.40, -.36, .40), (0, 1, .5), en='mundo')), 's', .28), (4.88, alas(gesto((.40, .70, .58), (-.40, -.38, .38), (0, 1, .5), en='mundo')), 's', .12), (5.02, alas(gesto((.40, .75, .58), (-.38, -.36, .40), (0, 1, .5), en='mundo')), 's', .12), (5.24, dict(c='concentra')), (5.30, dict(raiz=(0, 0, 0), cad=(0, -.05, 0), cadg=(6, 0, 0), cab=(20, 0, 0), ala=arriba, **pies(0, 0)), 's', .3)])
    for i in range(6): q = 5.70 + .28*i; K += [(q, dict(ala=arriba, cad=(0, -.03, 0)), 's', .14), (q + .14, dict(ala=dict(abajo, alza=-36), cad=(0, -.08, 0)), 's', .13)]
    K = une_k(K, [(6.2, dict(c='sorpresa', cab=(10, 0, 0))), (6.9, dict(c='emocion', cab=(-6, 0, 0), agua=0)), (7.34, dict(ala=dict(ALAS['copa'], alza=-10)), 's', .2), (7.6, dict(cab=(-24, 0, 0))), (8.0, dict(cab=(-16, 0, 0))), (8.12, dict(cab=(4, 0, 0), cad=(0, -.09, 0), c='feliz'), 'd', .06), (8.36, dict(cab=(0, 0, 0), cad=G_['cad'])), (8.50, dict(ala=dict(ALAS['imponente'], barre=40)), 'r', .24), (8.6, dict(boca=18)), (9.2, dict(boca=6)), (9.4, dict(ala=dict(ALAS['imponente'], barre=30))), (9.9, dict(ala=W0, c='sereno'), 's', .34), (10.1, dict(boca=0))],
              [(.60, dict(palD=(0, 0), pcab=(-22, 0, 0))), (1.5, dict(pcab=(-22, 0, 10))), (1.9, dict(pcab=(-10, 0, 0), pceja=.7)), (2.92, dict(pollo=Pz()), 'l', None), (2.93, dict(pollo=cae1), 'l', .01), (3.32, dict(pollo=cae1), 'l', None), (3.33, dict(pollo=piso_(P0[0], P0[2] - .16, 180, .05, (96, 180, 0))), 'l', .01), (3.34, dict(pcab=(-40, 0, 0), ppico=.6)), (4.1, dict(pollo=piso_(P0[0], P0[2] - .16, 180, .05, (96, 180, 0)))), (4.36, dict(pollo=Pz()), 's', .26), (4.4, dict(pcab=(14, 0, 0), pceja=-.8, ppico=0)), (5.0, dict(pcab=(-16, 0, 0), pceja=.8)), (5.97, dict(pollo=Pz()), 'l', None), (5.98, dict(pollo=vuela1), 'l', .01), (7.29, dict(pollo=vuela1), 'l', None), (7.30, dict(pollo=alcabo), 'l', .01), (8.10, dict(pollo=alcabo), 'l', None), (8.11, dict(pollo=CAS()), 'l', .01), (6.6, dict(pfeliz=0)), (6.7, dict(pfeliz=1), 'l', .05), (8.14, dict(pel=(-.01, 0, 0, 0), pcab=(0, 0, 0)))], firme(8.7, 9.8),
              [(7.30, dict(heli=None)), (7.60, dict(heli=lugar('Casco', (.24, 1.36, .02), (0, 24, 0), 1.15), helb=1), 's', .3), (9.9, dict(heli=lugar('Casco', (.24, 1.36, .02), (0, 24, 0), 1.15), helb=1)), (8.2, dict(helf=1)), (10.2, dict(heli=None), 's', .3), (10.3, dict(helb=0, helf=0))], [(10.0, dict(pollo=CAS())), (10.34, dict(pollo=CAS())) ])
    def ex(t, q):
        f = pulso(t, .95, 1.05, 2.7, 2.78) + pulso(t, 5.70, 5.76, 8.05, 8.12) + .9*pulso(t, 2.8, 2.86, 3.28, 3.32); o = {}
        if f > .01: v = 60*math.sin(t*TAU*(6.5 if t > 5 else 4.6)); o.update({'palD': (40*f + v*f, 10), 'palI': (40*f + v*f, 10), 'pel': (.02*abs(math.sin(t*TAU*4.6))*f*(t < 2.8), 0, 0, 0)})
        return o
    return dict(K=[k for k in K if 'alas' not in k[1]], extra=ex, fx=lambda t, C: une(*[suelo(i, t, q, P0[0], P0[2], .5) for i, q in enumerate((3.32,))], palabra_('FxPaf', t, 3.33, (.02, .55, .80), .8, .5, gy=-30), plumones(t, 3.33, (P0[0], .2, P0[2] - .1), (0, 3), .3, 1.2, .8), sudor(t, 3.4, 4.1), rafaga(t, 5.75, 7.25, (0, .25, .35), (0, .95, 1.35), .8, .25, .18, 2.2), palabra_('FxAlerta2', t, 6.25, (-.30, 1.50, .15), .9, .5, gy=-30), corazones(t, 8.45, 1.4, (0, 1.66, .10), 4, .34), destellito(0, t, 8.7, (.30, 1.40, .25), 1.4), destellito(1, t, 9.0, (-.32, 1.30, .25), 1.2)), pest=(2.4, 4.4))

@clip('Se_le_cayo_una_pluma', 8.6, (.66, 2.42, 6.70))
def _(M):
    A, B = V(.26, 1.02, .10), V(.16, .014, .62); lev = 2.42; PI_ = lambda s=1.7: None
    K = une_k([(.05, dict(c='vanidad', cab=(-6, 16, 8))), (.50, dict(alas(dict(des=.5, alza=-20, barre=20)))), (.66, dict(alas(dict(des=.7, alza=10, barre=30)), cab=(-8, 16, 12)), 'r', .14), (.95, dict(ala=W0, cab=(-6, 0, 0)), 's', .2), (1.25, dict(cab=(-4, 10, 0), c='serio')), (1.44, dict(cab=(6, 30, 10), c='alerta'), 'd', .06)],
              [(2.30, dict(c='sorpresa')), (lev, dict(c='susto', cab=(34, 16, 0), boca=22), 'd', .06), (2.72, dict(ambas(PEINA), cab=(26, 10, 0)), 'd', .18), (3.10, dict(cab=(30, 14, 0))), (3.30, dict(cad=(0, -.20, .02), cadg=(30, 0, 0), pec=(10, 0, 0), raiz=(.04, 0, .12), cab=(44, 10, 0), c='llora', boca=8, **pies(.04, .12)), 's', .30), (3.42, alas(gesto((.40, .50, .40), (-.40, -.80, .36), (0, .3, 1), en='mundo'), PECHO_), 's', .26), (5.55, alas(gesto((.40, .50, .40), (-.40, -.80, .36), (0, .3, 1), en='mundo'), PECHO_)), (5.92, alas(gesto((.42, .74, .30), (-.72, .20, .40), (0, 1, -.2))), 's', .34)],
              [(3.8, dict(boca=20, cab=(-26, 0, 0), pec=(-8, 0, 0))), (4.5, dict(boca=24, cab=(-28, 0, 6))), (4.9, dict(boca=4, cab=(36, 10, 0), pec=(10, 0, 0))), (5.6, dict(c='triste', boca=0, cab=(34, 12, 0))), (5.95, dict(c='concentra', cab=(24, 10, 0)))],
              [(6.10, dict(raiz=(0, 0, 0), cad=(0, -.05, 0), cadg=(4, 0, 0), pec=(-4, 0, 0), cab=(6, 40, 0), **pies(0, 0)), 's', .24), (6.14, dict(alas(dict(des=.34, alza=8, barre=-4))), 's', .22), (5.8, dict(boca=9)), (5.94, dict(boca=3)), (6.46, dict(cab=(2, 74, 0)), 's', .2), (6.60, dict(cab=(6, 78, 0))), (6.70, dict(cab=(26, 86, 0), boca=3), 'a', .08), (6.80, dict(boca=9)), (6.90, dict(cab=(4, 50, 0), boca=0)), (7.1, dict(cab=(4, 40, 16), c='astuto')), (7.30, dict(cab=(-8, 0, 0), c='vanidad', comis=(.9, .5)), 's', .12), (7.34, dict(ala=dict(ALAS['imponente'], barre=40, dedos=1), pec=(-10, 0, 0), abanico=.8), 'r', .22), (8.0, dict(ala=dict(ALAS['imponente'], barre=34))), (8.4, dict(W_, pec=G_['pec'], abanico=0, comis=(0, 0), cab=(0, 0, 0), c='orgullo'), 's', .3)],
              [(1.5, dict(hcab=(30, -20, 0))), (2.5, dict(helb=1, hcab=(20, 0, 0))), (3.7, dict(heli=None)), (4.1, dict(heli=lugar('mundo', (-.26, 1.06, .52), (10, 160, 0), 1.15), helb=1), 's', .4), (5.7, dict(heli=lugar('mundo', (-.24, 1.0, .50), (10, 160, 0), 1.15), helb=1)), (6.2, dict(heli=None), 's', .4), (6.4, dict(helb=0, hcab=(0, 0, 0)))])
    def ex(t, q):
        so = pulso(t, 3.6, 3.7, 4.9, 5.0); return {'+cad': (0, .012*math.sin(t*26)*so, 0), '+pec': (3*math.sin(t*26 + 1)*so, 0, 0), 'aire': 1.2*math.sin(t*13)*so} if so > .01 else None
    def fx(t, C):
        o = pluma_cae(9, t, .70, lev, A, B)
        if lev <= t < 5.55: o = {'FxPlumon9': dict(p=B, g=(0, 100, 0), s=1.7)}
        elif 5.55 <= t < 6.70: u = suave((t - 5.55)/.37); Rq, f = C[0].espacio('Cabeza'); q = f((0, .985, .335)); g0 = giro(0, 100, 0); o = {'FxPlumon9': dict(p=B*(1 - u) + q*u + Y*.05*4*u*(1 - u), g=mezcla_giro(g0, Rq @ giro(0, 90, 0), u), s=1.7)}          # la recoge con el ala y se la lleva en el pico
        elif t >= 6.70: o = {}
        return une(o, lagrimas(t, 3.7, 5.6, 1.1, 1.5), nube_triste(t, 3.7, 5.4, (0, 1.70, .20)), palabra_('FxAlerta2', t, 2.44, (.06, 1.66, .2), 1.1, .5, gy=-20), palabra_('FxPaf', t, 6.71, (.42, 1.42, .3), .65, .34, gy=-20), destellito(0, t, 7.4, (.45, 1.30, .22), 1.8), destellito(1, t, 7.6, (-.42, 1.22, .22), 1.5), destellito(2, t, 7.8, (.12, 1.42, .24), 1.2))
    return dict(K=[(k[0], {a: b for a, b in k[1].items() if a != 'alas'}, *k[2:]) for k in K], extra=ex, fx=fx, pest=(1.0,))

CASCO_P = lambda x, z, y=0.0, g=(-8, 0, 0): lugar('piso', (x, 0.150 + y, z), g, 1.0)
@clip('Se_peina', 8.8, (1.30, 3.92, 5.22, 7.30))
def _(M):
    HP = CASCO_P(.46, .34, 0, (-14, -40, 0)); PEI = lambda y=1.27, z=.06, g=(0, 90, 0): lugar('Cabeza', (.05, y, z), g, 1.5); SAL = lambda s=.95: lugar('Casco', (.150, 1.268, -.010), (0, 24, -34), 1.15)
    K = une_k([(.05, dict(c='serio')), (.40, dict(cab=(0, 34, 0)), 's', .07), (.62, dict(cab=(0, -34, 0)), 's', .07), (.85, dict(cab=(0, 0, 0), masca=NADA, mangas=0), 's', .1), (.92, ambas(PEINA), 's', .3), (1.0, dict(casco=None)), (1.30, dict(casco=lugar('Cabeza', (.10, 1.42, .16), (0, 0, 0), 1.0, arco=0)), 's', .26), (1.70, dict(casco=HP), 's', .36), (1.32, dict(cop=0.0)), (1.44, dict(cop=1.0), 'r', .14), (1.32, ambas(ALTO), 's', .24), (1.72, alas(gesto((.52, .56, .28), (.02, -.55, .20), (0, 0, 1))), 's', .32), (1.74, dict(cab=(30, 40, 0)), 's', .2)],
              [(2.05, dict(W_, c='vanidad', cab=(26, 40, 0)), 's', .24), (2.30, dict(cab=(26, 40, 14))), (2.60, dict(cab=(26, 40, -12))), (2.86, dict(cab=(18, 36, 0))), (3.02, dict(peine=PEI(1.22, .16)), 's', .01), (3.0, dict(peine=NADA), 'l'), (3.02, dict(alas(PEINA), c='concentra', cab=(10, 16, 0)), 's', .26), (3.42, alas(gesto((.45, 1.03, .16), (-.72, .55, .10)))), (3.62, alas(PEINA)), (3.72, alas(gesto((.45, 1.02, .16), (-.72, .55, .10)))), (3.92, alas(PEINA)), (4.08, alas(PEINA))],
              [(3.30, dict(peine=PEI(1.255, -.02), cop=.55)), (3.42, dict(peine=PEI(1.225, .14))), (3.62, dict(peine=PEI(1.25, -.03), cop=.25)), (3.72, dict(peine=PEI(1.22, .14))), (3.92, dict(peine=PEI(1.24, -.05), cop=.04)), (4.10, dict(peine=PEI(1.24, -.05)), 's', None), (4.30, dict(W_, peine=lugar('raiz', (.22, .70, .12), (0, 90, 0), .02), cab=(26, 40, 0), c='vanidad', comis=(.8, .4)), 's', .22), (4.32, dict(peine=NADA), 'l', .02), (4.70, dict(parp=(1, 0)), 'l', .05), (4.92, dict(parp=(1, 0))), (5.0, dict(parp=(0, 0)))],
              [(5.18, dict(cop=.04)), (5.26, dict(cop=1.25), 'r', .08), (5.24, dict(c='susto', comis=(0, 0), cab=(12, 36, 0)), 'd', .06), (5.62, dict(cab=(24, 40, 10))), (5.8, dict(c='aburrido')), (6.1, dict(cab=(8, 0, 0))), (6.34, dict(aire=1.4)), (6.6, dict(aire=0, cab=(14, 0, 0)))],
              [(6.70, dict(alas(gesto((.52, .56, .28), (.02, -.55, .20), (0, 0, 1))), cab=(24, 34, 0)), 's', .28), (6.72, dict(casco=HP), 's', None), (7.02, dict(casco=lugar('Cabeza', (.06, 1.44, .12), (0, 0, 0), 1.0), cab=(0, 0, 0)), 's', .3), (7.04, dict(ambas(ALTO), cop=1.0), 's', .28), (7.30, ambas(PEINA), 'a', .16), (7.30, dict(casco=None, cop=0.0, cad=(0, -.10, 0)), 'a', .12), (7.46, dict(cad=G_['cad'])), (7.36, dict(parp=(1, 1)), 'l', .04), (7.52, dict(parp=(0, 0)), 'l', .05), (7.70, dict(W_, c='orgullo', cab=(-6, 0, 0)), 's', .24), (7.96, dict(masca=None, mangas=1), 's', .2), (8.10, dict(cab=(-6, 0, 10), comis=(.7, .3))), (8.6, dict(cab=(0, 0, 0), comis=(0, 0)))],
              [(1.0, dict(helb=1)), (1.75, dict(helb=0)), (5.24, dict(helb=1, hel=(.10, 0, 0, 0)), 'd', .08), (5.7, dict(helb=0, hel=(0, 0, 0, 0))), (6.8, dict(helb=1)), (7.5, dict(helb=0)), (2.2, dict(hcab=(0, 30, 10)))])
    return dict(K=K, fx=lambda t, C: une(destellito(0, t, 4.72, (.30, 1.18, .34), 1.5), destellito(1, t, 2.4, (.40, .52, .52), 1.1), plumones(t, 5.24, (0, 1.24, 0), (0, 3), .25, 1.3, .7), sudor(t, 5.7, 6.3), palabra_('FxToc', t, 7.31, (.22, 1.62, .15), .7, .3, gy=-20)), pest=(1.5, 2.9, 6.2))

@clip('Lentes_de_aviador', 6.0, (1.36, 3.40))
def _(M):
    PU = lambda y=0.0, z=0.0, g=0.0: lugar('Cabeza', (0, 1.082 + y, .205 + z), (g, 0, 0), 1.06)
    K = une_k([(.05, dict(c='vanidad')), (.42, dict(alas(BOLSILLO), cab=(18, 14, 0)), 's', .26), (.62, dict(lentes=lugar('raiz', (.10, .78, .20), (0, 0, 0), .02)), 'l', .01), (.86, dict(lentes=lugar('raiz', (.06, .96, .44), (0, 0, 0), 1.06), cab=(4, 0, 0)), 's', .22), (.86, alas(SOST), 's', .24), (1.10, dict(lentes=lugar('raiz', (.02, 1.08, .40), (0, 0, 0), 1.06)), 's', .2), (1.36, alas(LENTE), 's', .26), (1.36, dict(lentes=PU(), cab=(-10, 0, 0)), 'a', .16), (1.62, dict(W_, cab=(-6, -16, 6), comis=(.9, .3), c='orgullo'), 's', .22), (1.7, dict(viento=3.4)), (2.05, dict(alas(None, CADERA), pec=(-8, 0, 0), cadg=(0, 0, 4), pI=pie(-.16, .08, -30)), 's', .3), (2.5, dict(cab=(-6, -20, 8))), (2.66, dict(cab=(-6, 20, -8)), 's', .12), (3.1, dict(viento=3.4))],
              [(3.30, dict(lentes=PU()), 's', None), (3.42, dict(lentes=PU(-.035, .030, 18)), 'a', .10), (3.36, dict(viento=0)), (3.50, dict(c='sorpresa', cab=(0, 0, 0), comis=(0, 0), viento=0), 'd', .07), (3.9, dict(c='astuto', mira=(0, -8))), (4.20, alas(gesto((.45, .84, .24), (-.80, .42, .10))), 's', .26), (4.42, alas(LENTE), 'r', .16), (4.24, dict(lentes=PU(-.035, .030, 18)), 's', None), (4.42, dict(lentes=PU(.012, 0, -4), cab=(-10, 0, 0), mira=(0, 0)), 'r', .16), (4.44, dict(c='orgullo', comis=(.6, .9))), (4.8, dict(W_, pec=G_['pec'], cadg=G_['cadg'], pI=pie(-.100, .020, -14)), 's', .24), (5.1, dict(lentes=PU()), 's', None), (5.16, alas(LENTE), 's', .24), (5.44, dict(alas(BOLSILLO), comis=(0, 0)), 's', .26), (5.44, dict(lentes=lugar('raiz', (.08, .80, .22), (0, 0, 0), .02)), 's', .3), (5.46, dict(lentes=NADA), 'l', .02), (5.8, dict(W_, cab=(0, 0, 0)), 's', .26)],
              [(3.40, dict(helb=0)), (1.4, dict(helf=0)), (1.5, dict(helf=1)), (3.4, dict(helf=0))])
    return dict(K=K, fx=lambda t, C: une(destellito(0, t, 1.42, (.13, 1.18, .30), 2.2), destellito(1, t, 2.72, (-.14, 1.16, .30), 1.8), rafaga(t, 1.7, 3.2, (-.6, .9, .6), (.4, 1.0, -1.4), .8, .4, .3, 1.8), notas(t, 1.8, 3.2, (.30, 1.10, .24)), palabra_('FxFiu', t, 3.42, (.34, 1.30, .3), .55, .3, gy=-20), destellito(2, t, 4.46, (.13, 1.18, .30), 2.0)), pest=(.7,))

@clip('Plan_de_vuelo', 9.2, (.62, 3.0, 5.30))
def _(M):
    MP = lambda g=(0, 0, 0), y=.004, s=1.55, z=.74: lugar('piso', (0, y, z), g, s); HE = lambda x, y, z, yaw=180, g=0: lugar('mundo', (x, y, z), (g, yaw, 0), 1.25)
    ap = lambda x, z, y=.05: dict(pD=pie(x, z, -6, y, tar=36, punta=16), gar=(.22, 0))
    K = une_k([(.05, dict(c='serio')), (.34, dict(alas(BOLSILLO), cab=(20, 14, 0)), 's', .24), (.40, dict(mapa=lugar('piso', (.10, .80, .24), (0, 0, 90), .02)), 'l', .01), (.62, dict(mapa=MP((0, 180, 0), .02)), 'a', .20), (.62, alas(BAJO), 'a', .2), (.95, dict(W_, cab=(34, 0, 0), c='concentra'), 's', .26)],
              [(1.40, dict(ap(.20, .62), cad=(-.05, -.06, .02), cadg=(12, 0, -6)), 's', .3), (1.8, dict(ap(.06, .72)), 's', .3), (2.05, dict(ap(-.10, .66, .06)), 's', .2), (2.36, dict(ap(-.22, .84, .06), cab=(38, -10, 0)), 's', .24), (2.50, dict(ap(-.22, .84, .015)), 'a', .08), (2.64, dict(ap(-.22, .84, .06)), 'd', .1), (2.78, dict(ap(-.22, .84, .015)), 'a', .08), (3.0, dict(ap(-.22, .84, .05), boca=10)), (3.2, dict(boca=0))],
              [(3.45, dict(pD=pie(.100, .020, 14), cad=G_['cad'], cadg=G_['cadg'], gar=0, c='orgullo', cab=(26, 0, 0)), 's', .3), (4.0, dict(c='aburrido', cab=(26, -12, 0))), (4.7, dict(c='sorpresa', cab=(30, 0, 20))), (5.0, dict(c='alerta', cab=(34, 0, 60)), 's', .2), (5.30, dict(c='susto', cab=(30, 0, 0)), 'd', .07), (5.5, dict(mira=(18, 6))), (5.8, dict(mira=(-18, 6))), (6.0, dict(mira=(0, 0), cab=(6, 40, 0), c='alerta'), 's', .08), (6.3, dict(cab=(6, -40, 0)), 's', .08), (6.55, dict(cab=(32, 0, 0), c='miedo'), 's', .1)],
              [(6.70, dict(mapa=MP((0, 180, 0), .004)), 's', None), (6.66, dict(pD=pie(.16, .60, 0, .05, tar=36, punta=16), gar=(.4, 0), cad=(-.05, -.06, .02)), 's', .22), (6.76, dict(pD=pie(.16, .60, 0, .02, tar=36, punta=16))), (7.12, dict(mapa=MP((0, 360, 0), .004)), 's', .4), (7.10, dict(pD=pie(-.10, .56, 0, .02, tar=36, punta=16)), 's', .36), (7.4, dict(pD=pie(.100, .020, 14, arco=.04), cad=G_['cad'], gar=0), 's', .24), (7.45, dict(c='orgullo', cab=(-8, 0, 0), comis=(.5, .5))), (7.9, dict(mira=(-16, 0))), (8.3, dict(mira=(0, 0), cab=(0, 0, 0))), (8.50, dict(mapa=MP((0, 360, 0), .004)), 's', None), (8.78, dict(mapa=MP((0, 420, 60), .5, .02, .30)), 's', .26), (8.80, dict(mapa=NADAP), 'l', .02), (8.56, dict(alas(BAJO), cab=(22, 0, 0), comis=(0, 0)), 's', .22), (8.78, alas(BOLSILLO), 's', .2), (9.0, dict(W_, cab=(0, 0, 0)), 's', .2)],
              [(.9, dict(helb=1)), (1.3, dict(heli=HE(-.38, .52, .70, 130, 14), helb=1), 's', .5), (3.2, dict(heli=HE(-.38, .52, .70, 130, 14))), (3.45, dict(heli=HE(.02, .34, .92, 170, 20)), 's', .3), (3.6, dict(hcab=(0, 34, 0))), (3.75, dict(hcab=(0, -34, 0))), (3.9, dict(hcab=(0, 34, 0))), (4.05, dict(hcab=(0, -34, 0))), (4.2, dict(hcab=(0, 0, 0))), (4.3, dict(heli=HE(.02, .34, .92, 170, 20))), (4.7, dict(heli=HE(.02, .34, .92, 530, 20)), 's', .4), (5.3, dict(heli=HE(.10, .50, .86, 560, 10))), (7.3, dict(heli=HE(-.36, .84, .56, 510, 10))), (7.6, dict(helf=1)), (8.0, dict(heli=HE(-.36, .84, .56, 510, 10))), (8.5, dict(heli=lugar('Casco', (.150, 1.268, -.010), (0, 384, -34), 1.15), helf=1), 's', .45), (8.7, dict(helb=0, helf=0))])
    return dict(K=K, fx=lambda t, C: une(suelo(0, t, .63, 0, .74, .7), golpe(0, t, 2.50, (-.20, .06, .90), .55), golpe(1, t, 2.78, (-.20, .06, .90), .55), palabra_('FxEpa', t, 4.62, (.10, 1.62, .1), 1.0, .6, gy=-20), palabra_('FxAlerta2', t, 5.30, (.05, 1.62, .1), 1.0, .5, gy=-20), rubor(t, 5.5, 8.0, 1.2), sudor(t, 5.6, 6.6)), pest=(1.0, 3.5, 7.6))

@clip('Duerme_loop', 4.4, base=dict(vise=1.0, hud=0.0, masca=None, c='equis', equis=0, parp=(1, 1)))
def _(M):
    ZU = lugar('Casco', (.150, 1.268, -.010), (0, 24, -34), 1.15)
    def ex(t, q):
        a = TAU*t/4.4; b = math.sin(a); cae = campana(t, 3.55, .55)          # se va de lado, reacciona y vuelve
        return {'pD': [(1.0, pie(.015, .010, 6))], 'pI': [(1.0, pata((-.050, .235, .060), (0, -.5, 1), (0, -1, -.4), rod=(-.2, 1, .8)))], 'gar': (.10, .66), 'cad': (.045 + .012*b, -.055 + .010*b, 0), 'cadg': (5 + 1.5*b, 0, -3 + 9*cae), 'pec': (5 - 3*b, 0, 2), 'cab': (30 + 4*b - 8*cae, 26, 14 + 16*cae), 'aire': 1.7*b, 'des': .05 + .03*b, 'barre': -17 + 2.5*b, 'alza': (3*b, 3*b), 'cola': (27 + 2*b, 0, 0), 'boca': max(0, 7*b), 'helb': 0, 'hel': (-.006, 14 + 3*b, 0, 0), 'hcab': (24 + 4*b, 0, 0)}
    return dict(K=[(0, {})], extra=ex, vive=0, fx=lambda t, C: zetas(t, 4.4, (.30, 1.30, .10)))

# ============================================================================== golpes, victoria y derrota
@clip('Golpe', .66)
def _(M): return dict(K=[(0, dict(c='serio')), (.05, dict(c='dolor', cab=(-20, 24, 0), pec=(-10, 0, 0), raiz=(0, 0, -.05), tw=18, ala=dict(ALAS['copa'], des=.5, alza=30), helb=1, hel=(.06, 0, 0, 14)), 'd', .05), (.20, dict(cab=(10, -6, 0), pec=(4, 0, 0)), 's', .14), (.60, dict(QUIETO, raiz=(0, 0, 0), c='enojo', helb=0, hel=(0, 0, 0, 0)), 's', .36)], fx=lambda t, C: une(golpe(0, t, .02, (0, 1.0, .20), 1.2), plumones(t, .03, (0, 1.0, .1), (0, 4), .35, .9)))
@clip('Bloqueo', .74, (.12,))
def _(M):
    esc = ambas(gesto((.40, .74, .30), (-.80, .34, .12), des=.62)); return dict(K=[(.10, dict(esc, c='concentra', cad=(0, -.12, -.03), cadg=(12, 0, 0), cab=(12, 0, 0), raiz=(0, 0, 0)), 'd', .10), (.15, dict(raiz=(0, 0, -.07), pec=(-8, 0, 0)), 'd', .04), (.36, dict(esc, raiz=(0, 0, -.05))), (.66, dict(QUIETO, **W_, raiz=(0, 0, 0), c='enojo'), 's', .26)], fx=lambda t, C: une(golpe(1, t, .12, (0, .86, .42), 1.1), aire(2, t, .12, (0, .86, .44), (0, 0, 0), (.1, .6), .28), plumones(t, .13, (0, .9, .4), (0, 3), .3, .9)))
@clip('Golpe_fuerte', 2.4, (.04, 1.36))
def _(M):
    y = lambda t: k1(t, (.03, 0), (.36, .62, 'd'), (.72, .50, 's'), (1.02, .78, 's'), (1.36, 0, 's')); z = lambda t: k1(t, (.03, 0), (.50, -.95, 'd'), (1.0, -1.05), (1.36, -.70, 's'), (1.9, -.70), (2.3, 0, 's'))
    K = une_k([(0, dict(hz=0, c='serio')), (.04, dict(c='equis', cab=(-30, 0, 0), pec=(-14, 0, 0), ala=dict(ALAS['copa'], des=.8, alza=-40), **AIRE_), 'd', .04), (.34, dict(gir=(-200, 0, 0), nivel=0), 'l', .30), (.05, dict(nivel=0, gir=(0, 0, 0)), 'l', .01), (.58, dict(gir=(-360, 0, 0), nivel=1), 'd', .24), (.56, dict(hz=0), 'l'), (.60, dict(hz=9, bate=1, ala='planeo', c='susto', abanico=1, cola=(-10, 0, 0), cab=(0, 0, 0), pec=(0, 0, 0)), 'l', .05), (.95, dict(TREN, hz=7), 's', .2), (1.0, dict(c='enojo'))], [(k[0], {a: ((-360 - 24, 0, 0) if a == 'gir' and b[0] < 0 else (-360, 0, 0) if a == 'gir' else b) for a, b in k[1].items() if a != 'raiz'}, *k[2:]) for k in aterriza(1.36, 0, -.70, 0, .3)], [(1.35, dict(raiz=(0, 0, -.70)), 'l', .01), (1.92, dict(pD=pie(.10, -.44, 14, .06), pI=pie(-.10, -.68, -14)), 's', .2), (2.12, dict(pI=pie(-.10, -.20, -14, .06)), 's', .2), (2.32, dict(pies(0, 0), raiz=(0, 0, 0)), 's', .2), (1.70, dict(cab=(0, 40, 0)), 's', .07), (1.90, dict(cab=(0, 0, 0)), 's', .07)], asusta(.05, 1.6), [(.10, dict(heli=lugar('mundo', (.30, 1.75, -.4), (0, 40, 30), 1.15)), 'd', .2), (1.0, dict(heli=lugar('mundo', (.25, 1.70, -.8), (0, 400, 0), 1.15))), (1.5, dict(heli=lugar('Casco', (.150, 1.268, -.010), (0, 384, -34), 1.15)), 's', .4)])
    return dict(K=K, extra=lambda t, q: {'raiz': (0, y(t), z(t))} if .03 < t < 2.3 else None, fx=lambda t, C: une(golpe(0, t, .04, (0, .95, .20), 1.9), palabra_('FxAu', t, .08, (.10, 1.75, -.1), 1.2, .5, gy=-40), plumones(t, .05, (0, 1.0, 0), (0, 8), .6, 1.7), suelo(1, t, 1.37, 0, -.70, .9)))
AIRE_ = dict(pD=pata((.12, .14, .20), (.2, .2, 1), (0, -1, .2)), pI=pata((-.12, .10, .14), (-.2, .2, 1), (0, -1, .2)))
@clip('Aturdido_loop', 1.8)
def _(M):
    def ex(t, q): a = TAU*t/1.8; return {'+cad': (.035*math.sin(a), -.03 + .012*math.cos(2*a), .02*math.cos(a)), '+cadg': (5*math.cos(a), 0, 8*math.sin(a)), '+pec': (6 + 4*math.cos(a), 0, 5*math.sin(a + .5)), 'cab': (10 + 6*math.cos(a), 0, 15*math.sin(a + .9)), 'alza': (12 + 8*math.sin(a), 12 - 8*math.sin(a)), 'des': (.30 + .06*math.sin(a), .30 - .06*math.sin(a)), 'boca': 9 + 4*math.sin(a), 'lengua': .8, 'cola': (22, 12*math.sin(a), 0), 'hcab': (0, 0, 20*math.sin(a)), 'hel': (0, 0, 0, 12*math.sin(a)), 'pD': [(1.0, pie(.130, .02, 22))], 'pI': [(1.0, pie(-.130, .03, -22))]}
    return dict(K=[(0, dict(c='mareo', helf=0))], extra=ex, fx=lambda t, C: mareo(t + 9*1.8/1.8, 0, 99, 'Casco', (0, 1.42, 0), .27, 3, 1.25, 1/1.8), vive=0)

@clip('Victoria', 7.4, (.50, 4.86, 5.60))
def _(M):
    R1 = Ruta([(.50, (0, 0, 0)), (.86, (0, .85, .05)), (1.20, (0, 1.10, .12)), (1.50, (.02, 1.02, .10)), (1.90, (.62, 1.62, .05)), (2.28, (.62, 2.32, .05)), (2.62, (.10, 2.10, .05)), (2.76, (0, 1.96, .05)), (3.05, (-.38, 2.36, .05)), (3.42, (-.66, 1.92, .05)), (3.78, (-.38, 1.32, .05)), (4.14, (0, .96, .10)), (4.50, (.02, .55, .06)), (4.86, (0, 0, 0))], v0=(0, 2.3, 0), v1=(0, -1.3, 0), yaw=0, banca=0); R1.peso = lambda t: 0.0
    HX = lambda u: 16*math.sin(u)**3; HY = lambda u: 13*math.cos(u) - 5*math.cos(2*u) - 2*math.cos(3*u) - math.cos(4*u); hp = lambda u: V(HX(u)*.052, 2.30 + HY(u)*.052, -.05); t0, t1 = 1.46, 4.10; ang = lambda t: math.pi + TAU*suave((t - t0)/(t1 - t0))*1.0
    def ruta(t):
        if t < t0: w = suave((t - .5)/(t0 - .5)); a = V(0, 0, 0); b = hp(math.pi) - Y*.62; return a*(1 - w) + b*w + Y*.25*math.sin(math.pi*w)
        if t <= t1: return hp(ang(t)) - Y*.62
        w = suave((t - t1)/(4.86 - t1)); return (hp(math.pi) - Y*.62)*(1 - w)
    def ex(t, q):
        if not .5 <= t < 4.86: return None
        p = ruta(t); v = (ruta(min(4.86, t + .02)) - ruta(max(.5, t - .02)))/.04; w = pulso(t, t0, t0 + .15, t1 - .2, t1); return {'raiz': p, 'gir': (-6*w, 0, -lim(v[0]*17, -58, 58)*w)}
    def fx(t, C):
        o = {}; n = 0          # el corazón de humo se queda en el cielo
        for k in range(2):
            for i in range(NCINTA):
                f = n/(2*NCINTA - 1); n += 1; u0, u1 = math.pi + TAU*(f - .5/(2*NCINTA)), math.pi + TAU*(f + .5/(2*NCINTA)); hecho = ang(t) - .28 if t < t1 else math.pi*3
                if t < t0 or t > 7.0 or hecho < u1: continue
                a, b = hp(u0), hp(u1); d = b - a; L_ = float(np.linalg.norm(d)); z = d/L_; x = uni(np.cross(Z, z)); lat = 1 + .10*math.sin(t*9 - f*8)*(t > t1); o[f'FxCinta{k}_{i}'] = dict(p=a - V(0, 0, .10), g=np.column_stack([x, np.cross(z, x), z]), s=(.105*lat*(1 - sube(t, 6.6, 7.0)), .105, L_*1.10))
        return une(o, suelo(0, t, .51, 0, 0, .9), corazones(t, 4.9, 1.4, (0, 2.3, .05), 4, .5), suelo(1, t, 4.87, 0, 0, .8), destellito(0, t, 5.66, (.42, 1.32, .24), 2.0), destellito(1, t, 5.80, (-.42, 1.26, .24), 1.7), destellito(2, t, 6.1, (.10, 1.44, .26), 1.4), plumones(t, 5.6, (0, .9, 0), (0, 5), .55, 1.8))
    K = une_k([(.05, dict(c='feliz')), (.2, dict(boca=14)), (.5, dict(boca=6))], despega(.50, 5.6), [(1.3, dict(abanico=.5, cola=(-4, 0, 0), **COLG)), (4.2, dict(hz=5.6)), (1.6, dict(c='concentra')), (3.9, dict(c='feliz'))], aterriza(4.86, 0, 0, 0, .3), [(5.44, dict(cad=(0, -.12, 0), cadg=(12, 0, 0), ala=dict(ALAS['arriba'], alza=30)), 's', .2), (5.60, dict(cad=(0, .02, 0), cadg=(-2, 0, 0), pec=(-12, 0, 0), ala=dict(ALAS['imponente'], barre=46, dedos=1), abanico=1, cola=(0, 0, 0), cab=(-8, 0, 0), c='orgullo', comis=(.9, .9)), 'r', .2), (6.6, dict(ala=dict(ALAS['imponente'], barre=38))), (6.0, dict(cab=(-6, 16, 8))), (6.3, dict(cab=(-6, -16, -8))), (7.1, dict(QUIETO, comis=(0, 0), c='orgullo'), 's', .4), (5.9, dict(boca=0)), (4.86, dict(raiz=(0, 0, 0), gir=(0, 0, 0)), 'l', .01)], asusta(.5, 6.6), [(4.9, dict(helf=1)), (6.6, dict(helf=0))])
    return dict(K=[(k[0], {a: b for a, b in k[1].items() if not (a == 'gir' and 4.4 < k[0] < 4.85)}, *k[2:]) for k in K], extra=ex, fx=fx)

@clip('Muerte', 8.4, (.05, 2.30, 3.40, 4.36, 7.30))
def _(M):
    SU = dict(pD=pata((.10, .10, .10), (.2, .5, 1), (0, -1, .4)), pI=pata((-.11, .07, .05), (-.2, .4, 1), (0, -1, .4)), gar=.5); cx = lugar('Torax', (0, .80, -.12), (0, 0, 0), .02)
    AS = lambda x, z=0.0: gesto((.58, .36, -.62), (x, 1, z), (0, 0, 1), codo=(.6, -.3, 0), des=.26, en='mundo')
    PAR = lambda y, s, g=(0, 0, 0), z=-.55, x=0: lugar('mundo', (x, y, z), g, s)
    K = une_k([(0, dict(c='serio')), (.06, dict(c='sorpresa', cab=(-22, 0, 0), pec=(-12, 0, 0), raiz=(0, 0, -.05)), 'd', .05), (.34, dict(alas(PECHO_), cab=(10, 0, 0), pec=(6, 0, 0)), 's', .24), (.80, dict(c='dolor', raiz=(.07, 0, -.10), pD=pie(.20, -.12, 26, arco=.04), cadg=(6, 0, -8), cab=(4, 20, -12)), 's', .3), (1.30, dict(raiz=(-.08, 0, -.05), pI=pie(-.22, .02, -30, arco=.04), cadg=(8, 0, 10), cab=(6, -20, 14), c='mareo'), 's', .36), (1.72, dict(raiz=(.02, 0, -.08), pD=pie(.12, -.06, 14, arco=.03), cadg=(4, 0, 0), cab=(0, 0, 0), c='triste'), 's', .3)],
              [(1.92, dict(alas(PECHO_, VENIA), cab=(-26, -10, 0), boca=14), 's', .28), (2.6, dict(cab=(-30, 10, 6), boca=10)), (2.30, dict(c='llora'))],
              [(3.05, dict(cab=(-10, 0, 0), boca=0)), (3.10, dict(raiz=(0, 0, -.10), gir=(-10, 0, 0)), 's', .24), (3.24, dict(ala=dict(ALAS['copa'], alza=10)), 's', .2), (3.36, dict(cae=0), 'l'), (3.40, dict(cae=1, gir=(-86, 0, 0), raiz=(0, -.42, -.30), flojo=.6, c='equis', cab=(-16, 12, 0), ala=dict(ALAS['planeo'], des=.9, alza=0, barre=-10), cadg=(0, 0, 0), pec=(-4, 0, 0), cola=(4, 0, 0), abanico=.5, cad=(0, 0, 0), nivel=0, **SU), 'A', .32), (3.52, dict(bota=.07), 'd', .10), (3.64, dict(bota=0), 'a', .11), (3.8, dict(lengua=1, boca=12))],
              [(4.05, dict(parp=(0, 0), c='alerta', lengua=0, boca=0, cab=(14, 0, 0), flojo=.2), 's', .12), (4.18, alas(PECHO_, dict(des=.9, alza=0, barre=-10)), 's', .16), (4.34, alas(gesto((.50, .78, .34), (-.5, .2, .8)), dict(des=.9, alza=0, barre=-10)), 'a', .08), (4.35, dict(paraca=NADA_)), (4.36, dict(paraca=PAR(.10, .02)), 'l', .01), (4.62, dict(paraca=PAR(.30, .95)), 'r', .24), (4.60, dict(c='orgullo', cab=(6, 0, 0))), (4.95, dict(paraca=PAR(.34, .98, (0, 0, 5)))), (5.40, dict(paraca=PAR(-.62, 1.0, (-5, 0, 6), x=-.36)), 'a', .42), (5.10, dict(c='sorpresa')), (5.42, dict(c='equis', cab=(-14, 10, 0), ala=dict(ALAS['planeo'], des=.9, alza=0, barre=-10), flojo=1, lengua=1, boca=12), 'a', .12), (5.7, dict(paraca=PAR(-.80, 1.02, (-3, 0, 2), x=-.44)))],
              [(6.50, alas(dict(des=.9, alza=0, barre=-10), dict(des=.9, alza=0, barre=-10))), (6.90, alas(AS(.34), dict(des=.9, alza=0, barre=-10)), 's', .4), (7.10, alas(AS(-.05, .2), dict(des=.9, alza=0, barre=-10)), 's', .18), (7.30, alas(AS(.60), dict(des=.9, alza=0, barre=-10)), 'r', .16), (7.66, alas(AS(.42), dict(des=.9, alza=0, barre=-10))), (7.92, dict(alas(dict(des=.9, alza=0, barre=-10), dict(des=.9, alza=0, barre=-10))), 'A', .3)],
              [(.05, dict(helb=1)), (1.0, dict(heli=None)), (1.5, dict(heli=lugar('mundo', (.34, 1.35, .30), (0, 200, 0), 1.15), helb=1, hcab=(0, 0, 0)), 's', .5), (3.0, dict(heli=lugar('mundo', (.36, 1.30, .20), (0, 210, 0), 1.15))), (3.45, dict(heli=lugar('mundo', (.36, 1.42, -.10), (20, 220, 0), 1.15)), 'd', .2), (5.3, dict(heli=lugar('mundo', (.45, 1.50, -.20), (20, 230, 0), 1.15))), (6.2, dict(heli=lugar('mundo', (-.36, 1.12, -.55), (0, 100, 0), 1.15), hcab=(26, 0, 0)), 's', .7), (6.3, dict(helb=1)), (6.45, dict(helb=0)), (7.0, dict(heli=lugar('mundo', (-.36, 1.12, -.55), (0, 100, 0), 1.15), hcab=(-20, -30, 0))), (7.35, dict(hcab=(0, 30, 0), helf=1)), (8.1, dict(hcab=(30, 0, 0), helf=0))])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, .05, (0, .95, .20), 1.6), plumones(t, .06, (0, 1.0, .1), (0, 5), .45, 1.8), lagrimas(t, 2.0, 3.1, 1.1, 1.3), destellito(0, t, 2.32, (-.45, 1.62, .20), 1.2), suelo(1, t, 3.41, 0, -.7, 1.1), palabra_('FxPaf', t, 3.42, (0, .95, -.4), 1.1, .5, gy=-40), palabra_('FxFiu', t, 4.38, (-.2, 1.5, -.3), 1.0, .4, gy=-40), suelo(2, t, 5.42, 0, -.55, 1.3), bocanada(t, 5.40, (0, .06, -.55), .8, (0, 12), .8, 1.3, .06, .25), mareo(t, 5.9, 6.8, 'mundo', (0, .95, -.9), .22, 3, .9)), pest=(1.9,))
@clip('Derrotado_loop', 3.0, base=dict(cae=1, gir=(-86, 0, 0), raiz=(0, -.42, -.30), flojo=1, c='equis', cab=(-14, 10, 0), ala=dict(ALAS['planeo'], des=.9, alza=0, barre=-10), cadg=(0, 0, 0), pec=(-4, 0, 0), cola=(4, 0, 0), abanico=.5, cad=(0, 0, 0), nivel=0, lengua=1, boca=12, pD=pata((.10, .10, .10), (.2, .5, 1), (0, -1, .4)), pI=pata((-.11, .07, .05), (-.2, .4, 1), (0, -1, .4)), gar=.5))
def _(M):
    def ex(t, q): a = TAU*t/3.0; return {'+aire': 1.1*math.sin(a), 'heli': [(1.0, lugar('mundo', (.02, .50 + .008*math.sin(a), -.50), (0, 120, 0), 1.15))], 'hcab': (24 + 5*math.sin(a), 0, 0), 'helb': 0}
    return dict(K=[(0, {})], extra=ex, fx=lambda t, C: mareo(t + 6, 0, 99, 'mundo', (0, .55, -1.05), .24, 3, 1.0, 1/3.0), vive=0)

# ------------------------------------------------------------------------------ armar
def clips(solo=None):
    out = []
    for n, (T, f, b) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); d['K'] = [(k[0], dict(dict(mD=None, mI=None), **k[1]) if 'ala' in k[1] else k[1], *k[2:]) for k in d['K']] if any(k[1].get('mD') or k[1].get('mI') for k in d['K']) else d['K']; est = d.get('est', ()); ex = d.get('extra'); X_ = (lambda t, q, est=est, ex=ex: dict((ex(t, q) if ex else None) or {}, **(dict(estelas=cintas(est, t)) if est else {}))); p = actuar(L, d['K'], X_, d.get('fx'), d.get('base', b), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0)); out.append(Clip(n, T, p))
    return out
def todos(solo=None):
    import piloto_ataques as A
    return clips(solo) + A.clips(solo)
def animar(m, solo=None):
    """Hornea los clips en el halcón y los del recluta en el suyo."""
    import recluta; mr = recluta.montar(recluta.construir()); hornear(L.montar(m), mr, todos(solo)); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from piloto_ataques import IMP; return dict(MARCAS, **IMP)
