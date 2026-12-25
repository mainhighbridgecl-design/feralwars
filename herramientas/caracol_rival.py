"""El rival de los videos: el personaje DE VERDAD del juego (sus vóxeles, su tamaño y sus caras), con el mismo esqueleto que usa cuando está ocioso.

    g = Jugador('gato_maine_coon'); tris = g.tris(st, pose(cad=(0, 0, 0), brazo_d=(-50, 0, 0), ojos=5, boca=5))
Las posturas se dan en grados: x positivo inclina hacia adelante (los brazos y piernas que cuelgan van adelante con x negativo), y gira, z ladea.
Mira hacia +z; en los videos se lo da vuelta (mira=180) para que quede frente al monstruo.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import Escena, Estudio
import blando
from actor import ks, sube, pulso, lim, campana, FORMA
RAIZ = os.path.dirname(AQUI); K = 1/24; TAU = 2*math.pi
PADRE = dict(cuerpo=None, pierna_i=None, pierna_d=None, pie_i='pierna_i', pie_d='pierna_d', planta_i='pie_i', planta_d='pie_d', cabeza='cuerpo', brazo_i='cuerpo', brazo_d='cuerpo', antebrazo_i='brazo_i', antebrazo_d='brazo_d', cola='cuerpo')
def _piv(a=7.5): return {k: V(*v)*K for k, v in dict(cuerpo=(0, 11, 0), pierna_i=(-(a - 3.5), 11, 0), pierna_d=(a - 3.5, 11, 0), pie_i=(-(a - 3.5), 5, 0), pie_d=(a - 3.5, 5, 0), planta_i=(-(a - 3.5), 2, 0), planta_d=(a - 3.5, 2, 0), cabeza=(0, 24, 0), brazo_i=(-(a + 2.5), 21.5, 0), brazo_d=(a + 2.5, 21.5, 0), antebrazo_i=(-(a + 2.5), 16, 0), antebrazo_d=(a + 2.5, 16, 0), cola=(0, 11, -4)).items()}

BASE = dict(lugar=(0, 0, 0), mira=180.0, girar=(0, 0, 0), eje=(0, 11*K, 0), cad=(0, 0, 0), cuerpo=(0, 0, 0), cabeza=(0, 0, 0), brazo_d=(0, 0, 0), brazo_i=(0, 0, 0), codo_d=(0, 0, 0), codo_i=(0, 0, 0), pierna_d=(0, 0, 0), pierna_i=(0, 0, 0), rod_d=0.0, rod_i=0.0, planta_d=0.0, planta_i=0.0, cola=(0, 0, 0), ojos=0, boca=0, s=(1, 1, 1), tinte=(1, 1, 1), piso=True)
def pose(b=None, **k): p = dict(BASE if b is None else b); [None for a in k if a not in BASE and (_ for _ in ()).throw(KeyError(a))]; p.update(k); return p
def mezcla(a, b, w):
    if w <= 0: return a
    if w >= 1: return b
    o = {}
    for k in a:
        x, y = a[k], b[k]; o[k] = (x if w < .5 else y) if k in ('ojos', 'boca', 'piso') else (tuple(p*(1 - w) + q*w for p, q in zip(x, y)) if isinstance(x, tuple) else x*(1 - w) + y*w)
    return o
def claves(t, *L):
    """(segundo, postura[, forma]), ..."""
    if t <= L[0][0]: return L[0][1]
    for a, b in zip(L, L[1:]):
        if t < b[0]: return mezcla(a[1], b[1], lim(FORMA[b[2] if len(b) > 2 else 's']((t - a[0])/(b[0] - a[0]))))
    return L[-1][1]

class Jugador:
    def __init__(s, raza='gato_maine_coon'):
        s.P = _piv(8.0 if 'rottweiler' in raza else 7.5); st = Estudio(8, 8); e = Escena(os.path.join(RAIZ, f'arte3d/personajes/{raza}/ocio.glb')); s.partes = {}
        def lee(e): return [(e.nodos[i].get('name'), P, c, em, me) for i, P, c, em, me in blando._pieza0(st, e)]
        for n, P, c, em, me in lee(e):
            if n in s.P: s.partes[n] = (P - s.P[n], c, em, me)
        s.caras = {}
        for q in ('ojos', 'boca'):
            for k in range(6):
                L = lee(Escena(os.path.join(RAIZ, f'arte3d/caras/{raza}/vestida_{q}_{k}.glb')))
                if q == 'boca':          # la boca 0 trae también unos ojos, en el mismo lugar que los de verdad: se sacan
                    fuera = lambda P: ((P - s.P['cabeza'])[:, :, 1].min(1) > .245) & (np.abs(P[:, :, 0]).min(1) > .10); L = [(n, *(x[~fuera(P)] for x in (P, c, em, me))) for n, P, c, em, me in L]
                s.caras[q, k] = tuple(np.concatenate(x) for x in zip(*[(P - s.P['cabeza'] + V(0, 0, .011), c, em, me) for _, P, c, em, me in L]))
    def marcos(s, p):
        """Dónde queda cada parte: giro y lugar en el mundo."""
        R0 = ry(math.radians(p['mira'])) @ giro(*p['girar']); ej = np.asarray(p['eje'], float); o0 = np.asarray(p['lugar'], float) + ej - R0 @ ej; E = np.asarray(p['s'], float)
        g = dict(cuerpo=giro(*p['cuerpo']), cabeza=giro(*p['cabeza']), brazo_d=giro(*p['brazo_d']), brazo_i=giro(*p['brazo_i']), antebrazo_d=giro(*p['codo_d']), antebrazo_i=giro(*p['codo_i']), pierna_d=giro(*p['pierna_d']), pierna_i=giro(*p['pierna_i']), pie_d=giro(x=p['rod_d']), pie_i=giro(x=p['rod_i']), planta_d=giro(x=p['planta_d']), planta_i=giro(x=p['planta_i']), cola=giro(*p['cola'])); M = {}
        for n in ('cuerpo', 'pierna_i', 'pierna_d', 'pie_i', 'pie_d', 'planta_i', 'planta_d', 'cabeza', 'brazo_i', 'brazo_d', 'antebrazo_i', 'antebrazo_d', 'cola'):
            pa = PADRE[n]; M[n] = (g[n], s.P[n] + np.asarray(p['cad'], float)) if pa is None else (M[pa][0] @ g[n], M[pa][1] + M[pa][0] @ (s.P[n] - s.P[pa]))
        y = 0.0
        if p['piso']:          # los pies tocan el suelo: el cuerpo baja o sube lo que haga falta
            pl = [M[q][1] + M[q][0] @ V(0, -2*K, z) for q in ('planta_d', 'planta_i') for z in (-.06, .12)]; y = -min(q[1] for q in pl)
        return {n: (R0 @ (R*1.0), o0 + R0 @ (np.array([x[0], x[1] + y, x[2]])*E), E) for n, (R, x) in M.items()}, R0
    def tris(s, st, p, luz=dict(ganancia=1.0, emision=.22)):
        M, R0 = s.marcos(p); L = []; ti = np.asarray(p['tinte'], float); D = R0 @ np.diag(np.asarray(p['s'], float)) @ R0.T
        for n, (P, c, em, me) in list(s.partes.items()) + [('cabeza', s.caras['ojos', int(p['ojos'])]), ('cabeza', s.caras['boca', int(p['boca'])])]: R, x, _ = M[n]; L.append((P @ (D @ R).T + x, c*luz['ganancia']*ti, em*luz['emision'], me))
        return tuple(np.concatenate(x) for x in zip(*L))
    def punto(s, p, parte='cabeza', q=(0, .3, 0)): R, x, _ = s.marcos(p)[0][parte]; return x + R @ np.asarray(q, float)

# ------------------------------------------------------------------------------ posturas
QUIETO = pose(ojos=0, boca=0)
GUARDIA = pose(cuerpo=(8, 14, 0), cabeza=(-4, -12, 0), brazo_d=(-62, 0, 10), codo_d=(-62, 0, 0), brazo_i=(-48, 0, -10), codo_i=(-78, 0, 0), pierna_d=(16, 0, 4), rod_d=16, planta_d=-22, pierna_i=(-24, 0, -4), rod_i=20, planta_i=2, cola=(28, 0, 0), ojos=2, boca=2)
SUSTO = pose(GUARDIA, cuerpo=(-12, 6, 0), cabeza=(8, 0, 0), brazo_d=(-120, 0, 30), codo_d=(-30, 0, 0), brazo_i=(-120, 0, -30), codo_i=(-30, 0, 0), ojos=1, boca=5)
GOLPE = pose(GUARDIA, cuerpo=(-26, -10, 4), cabeza=(-24, 10, 6), brazo_d=(-30, 0, 46), codo_d=(-24, 0, 0), brazo_i=(-26, 0, -50), codo_i=(-24, 0, 0), pierna_d=(-14, 0, 5), rod_d=8, pierna_i=(20, 0, -5), rod_i=14, planta_i=-18, ojos=5, boca=5)
VUELA = pose(cuerpo=(-14, 0, 0), cabeza=(-14, 0, 0), brazo_d=(-150, 0, 34), codo_d=(-20, 0, 0), brazo_i=(-142, 0, -40), codo_i=(-24, 0, 0), pierna_d=(-46, 0, 8), rod_d=30, pierna_i=(-14, 0, -10), rod_i=52, cola=(-30, 0, 0), ojos=5, boca=5, piso=False)
TIRADO = pose(cuerpo=(4, 0, 0), cabeza=(14, 24, 0), brazo_d=(-24, 0, 74), codo_d=(-30, 0, 0), brazo_i=(-8, 0, -80), codo_i=(-18, 0, 0), pierna_d=(-14, 0, 12), rod_d=34, pierna_i=(-6, 0, -16), rod_i=12, cola=(70, 0, 0), ojos=5, boca=3, piso=False)
MAREADO = pose(cuerpo=(10, 0, 6), cabeza=(14, 0, 14), brazo_d=(6, 0, 12), codo_d=(-16, 0, 0), brazo_i=(4, 0, -10), codo_i=(-12, 0, 0), pierna_d=(-6, 0, 6), rod_d=12, pierna_i=(6, 0, -6), rod_i=12, ojos=5, boca=3)
def en_guardia(t, b=GUARDIA, z=0.0): return pose(b, cad=(0, 0, .02*math.sin(t*5.2)), cuerpo=(b['cuerpo'][0] + 2.5*math.sin(t*5.2 + .6), b['cuerpo'][1], b['cuerpo'][2]), brazo_d=(b['brazo_d'][0] + 5*math.sin(t*5.2 + 1.1), 0, b['brazo_d'][2]), brazo_i=(b['brazo_i'][0] - 5*math.sin(t*5.2 + 1.4), 0, b['brazo_i'][2]), cola=(b['cola'][0] + 6*math.sin(t*3.1), 14*math.sin(t*2.4), 0))
def mareado(t): return pose(MAREADO, cuerpo=(10 + 5*math.sin(t*4.1), 8*math.sin(t*2.9), 6*math.sin(t*3.4)), cabeza=(14*math.cos(t*4.6), 0, 16*math.sin(t*4.6)))
def camina(t, v=1.0, b=GUARDIA):
    a = math.sin(TAU*t*1.9*v); return pose(b, pierna_d=(-30*a, 0, 2), rod_d=8 + 26*max(0, -math.cos(TAU*t*1.9*v)), pierna_i=(30*a, 0, -2), rod_i=8 + 26*max(0, math.cos(TAU*t*1.9*v)), planta_d=0, planta_i=0, cuerpo=(b['cuerpo'][0], b['cuerpo'][1] + 6*a, 0))
def vuelo(t, t0, dura, alto, z0, dz, dx=0.0, vueltas=0.0, x0=0.0, cae=TIRADO, desde=GOLPE, final=-88):
    """Sale por el aire desde (x0, z0), cae a dz de distancia y queda acostado de espaldas. Devuelve la postura."""
    u = (t - t0)/dura; q = lim(u); v = 1 - (1 - q)**1.35; b1, b2 = lim((t - t0 - dura)/.26), lim((t - t0 - dura - .26)/.16); y = alto*4*q*(1 - q) + (.12*4*b1*(1 - b1) + .035*4*b2*(1 - b2) if u >= 1 else 0); an = (final - 360*vueltas)*(q**.92); P = mezcla(desde, VUELA, sube(t, t0, t0 + .10)); P = mezcla(P, cae, sube(t, t0 + dura*.82, t0 + dura + .10)); al = abs(math.sin(math.radians(an)))
    return pose(P, lugar=(x0 + dx*(v + .10*b1), y + .0 - .27*al*sube(t, t0 + dura*.6, t0 + dura), z0 + dz*(v + .10*b1)), girar=(an, 0, 0), piso=False) if u >= 0 else desde
def se_para(t, t0, P0, P1, dura=.75):
    """De tirado a parado, con las manos primero."""
    w = lim((t - t0)/dura); return claves(t, (t0, P0), (t0 + dura*.45, pose(GUARDIA, lugar=P0['lugar'][:1] + (0.0,) + P0['lugar'][2:], cuerpo=(58, 0, 0), brazo_d=(-70, 0, 8), brazo_i=(-70, 0, -8), codo_d=(-10, 0, 0), codo_i=(-10, 0, 0), pierna_d=(-70, 0, 6), rod_d=92, pierna_i=(-20, 0, -6), rod_i=70, ojos=0, boca=0)), (t0 + dura, P1)) if w > 0 else P0
