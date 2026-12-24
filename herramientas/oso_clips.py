"""Lo que hace el Oso forzudo cuando no está atacando: sus gracias, sus marchas, los golpes que recibe y la muerte (motor: oso_actor.py).

Todo sale del adjetivo. Tonelada es tan fuerte que no se da cuenta: la montaña que carga le pesa lo mismo que una mochila, y lo que no puede es
tomar el té sin romper la taza. Y Gramo, su entrenador de treinta gramos, prueba en cada animación con una piedrita y nunca la levanta. Hasta la
última: cuando Tonelada cae, Gramo se escupe las manos, se mete abajo y levanta AL OSO.

Con la montaña en la espalda está tranquilo (Idle). Cuando ve a alguien se la saca (Te_vio): cae, atraviesa el piso y queda el hoyo. Pelea sin ella
(Guardia) y, si se le pasa, mete el brazo al hoyo y la saca (Se_calma).
"""
import math
import numpy as np
import actor
from prismas import *
from oso_actor import *
import oso_actor
from actor import polvo, estrella, _lista, vuela, cae
X, Y, Z = X_, Y_, Z_

# ------------------------------------------------------------------------------ ayudas
def pe(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('pecho', tuple(p), g, s)
def cu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('cuerpo', tuple(p), g, s)
def mu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('mundo', tuple(float(x) for x in p), g, s)
def palma_en(s, c, dedos, cara, en='pecho', codo=(1, -.4, -.5), k=1.22):
    """Una mano pedida por donde va el CENTRO DE LA PALMA (c), hacia dónde van los dedos y hacia dónde mira la palma."""
    f = uni(dedos); n = np.asarray(cara, float); n = uni(n - f*np.dot(f, n)); return mano(tuple(np.asarray(c, float) - f*.070*k - n*.075*k), en, g=palma(s, f, n), codo=codo)
def mv(t, A, *pasos): return cadena(t, A, *[(a, b, dict(B) if isinstance(B, dict) else B) for a, b, B in pasos])
def resp(t, T=2.8, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .10) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def K(t, *k): return float(ks(t, *k))
def KV(t, *k): return tuple(float(x) for x in ks(t, *k))
def mezp(a, b, w):
    q = dict(a)
    for k in ('x', 'y', 'z', 'talon', 'giro', 'ladeo'): q[k] = a[k]*(1 - w) + b[k]*w
    return q
def pasa(a, b, w): return {l: (mezp(a[l], b[l], w) if a[l]['en'] == b[l]['en'] else (b[l] if w > .5 else a[l])) for l in 'DI'}
def pc(x=0.0, y=0.0, z=0.0, talon=0.0, g=0.0, ladeo=0.0): return dict(pie(x=x, y=y, z=z, talon=talon, giro_=g, ladeo=ladeo), en='cuerpo')          # un pie que va con el cuerpo (en el aire, tendido)
def cruza(t, A, B, a, b, alto=.06):
    """Pasa los dos pies de una postura a otra, primero uno y después el otro, levantándolos."""
    m = (a + b)/2; o = {}
    for l, t0, t1 in (('D', a, m + .04), ('I', m - .04, b)): u = lim((t - t0)/(t1 - t0)); q = mezp(A[l], B[l], suave(u)); q['y'] += alto*math.sin(math.pi*u); q['talon'] += 14*math.sin(math.pi*u); o[l] = q
    return o
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f
def en_pza(e, n, p): return e.pos[n] + e.W[n] @ (float(np.max(e.S.get(n, 1.0)))*(np.asarray(p, float) - e.P[n]))
def en_cab(e, p): return e.pos['Cabeza'] + e.W['Cabeza'] @ (np.asarray(p, float) - e.P['Cabeza'])
def en_palma(e, l, d=(0, 0, 0)): return e._en(l)[1](d)
def recuerda(e, clave, t, t0, fn):
    """Mide algo una sola vez, en el momento t0, y lo sigue contestando después."""
    M = e.__dict__.setdefault('mem', {})
    if t < t0: M.pop(clave, None); return fn()
    if clave not in M: M[clave] = fn()
    return M[clave]
def lleva_a(d): return lleva(Z, uni(np.asarray(d, float)))

# ------------------------------------------------------------------------------ posturas
sg = dict(D=1, I=-1)
CORREA = dict(D=palma_en(1, (.232, .940, .375), (-1, .25, .15), (0, -.1, -1), codo=(1, -.6, .2)), I=palma_en(-1, (-.232, .940, .375), (1, .25, .15), (0, -.1, -1), codo=(1, -.6, .2)))
CADERA_ = dict(D=palma_en(1, (.430, .610, .140), (-.55, -.25, .8), (-1, 0, -.4), codo=(1.2, .1, -.8)), I=palma_en(-1, (-.430, .610, .140), (.55, -.25, .8), (1, 0, -.4), codo=(1.2, .1, -.8)))
CUELGA = dict(D=mano((.560, .560, .120)), I=mano((-.560, .560, .120)))
FRENTE = dict(D=palma_en(1, (.330, .930, .560), (.10, 1, .10), (-.10, 0, 1), codo=(1, -.7, -.2)), I=palma_en(-1, (-.330, .930, .560), (-.10, 1, .10), (.10, 0, 1), codo=(1, -.7, -.2)))
ARRIBA = lambda l, x=.40, y=1.52, z=.08, cara=(0, 0, 1): palma_en(sg[l], (sg[l]*x, y, z), (sg[l]*.15, 1, 0), cara, codo=(1, .0, -.4))
PANZA_M = dict(D=palma_en(1, (.230, .700, .440), (-.8, -.1, .3), (-.25, 0, -1), codo=(1.2, -.2, -.2)), I=palma_en(-1, (-.230, .700, .440), (.8, -.1, .3), (.25, 0, -1), codo=(1.2, -.2, -.2)))
P_Q = dict(D=pie(x=.030, z=.015, giro_=14), I=pie(x=-.030, z=-.010, giro_=-16)); P_G = dict(D=pie(x=.110, z=.060, giro_=26), I=pie(x=-.110, z=-.050, giro_=-30))
GQ = dict(brazos=((28, 0), (28, 0))); GG = dict(brazos=((10, 120), (40, 10)))
QUIETA = con(manos=dict(D=CORREA['D'], I=CADERA_['I']), puno=(.75, .20), pies=P_Q, cab=(0, 0, 0), parp=(.16, .16), cejas=((.004, -4), (.004, -4)), gramo=GQ, montana=1.0, rodillas=.35)
QG = con(manos=FRENTE, puno=(.10, .10), pies=P_G, raiz=(0, -.070, .010), girar=(0, -12, 0), cadg=(9, 0, 0), pecho=(9, 0, 0), cab=(-15, 8, 0), rodillas=1.0, parp=(.10, .10), ceno=(16, 16), cejas=((-.004, 17), (-.004, 17)), bajo=(.25, .25), gramo=GG, montana=0.0)
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def g_(**k): return con(QG, **k)
def su(a, b, w=1.0): return tuple(x + y*w for x, y in zip(a, b))

# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 1.98, .10), dura=.8, tam=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxAviso': dict(p=V(*c) + V(0, .03*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=tam*K(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002)))}
def zetas(t, T, c=(.12, 1.10, .20)):
    out = {}
    for i in range(3): u = (t/T + i/3) % 1.0; out[f'FxZeta{i}'] = dict(p=V(*c) + V(.18*u + .04*math.sin(u*TAU), .46*u, 0), g=(0, -20, 14*math.sin(u*TAU)), s=(.6 + .8*u)*lim(u*6)*lim((1 - u)*4))
    return out
def brillos(t, t0, c, n=3, n0=0, R=.30, dura=.5, cada=.08, tam=1.0):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: a = 2.4*i + .7; out[f'FxBrillo{(n0 + i) % 5}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*R, math.cos(a)*R*.8, .08), g=(0, -20, 90*u), s=max(.002, tam*(1 - .22*(i % 3))*math.sin(math.pi*u)**.7))
    return out
def ting(t, t0, donde, tam=1.0, i=0, dura=.45):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return lambda e: {f'FxBrillo{i}': dict(p=donde(e) if callable(donde) else V(*donde), g=(0, -20, 90*u), s=max(.002, tam*math.sin(math.pi*u)**.7))}
def onda(t, t0, c, R=1.0, dura=.55, alto=1.0, k=0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.20 + .80*(1 - (1 - u)**2.2)); return {f'FxOnda{k}': dict(p=V(*c), g=(0, 30*u, 0), s=np.array([r, max(.05, alto*(1 - u*u)), r]))}
def marca(t, t0, t1, c, s=1.0, k=0):
    u = lim((t - t0)/.25)*(1 - lim((t - t1)/.16)); return {f'FxMarca{k}': dict(p=V(*c), g=(0, 14*math.sin(t*3), 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def franja(t, t0, t1, p, yaw=0.0, s=1.0, k=0):
    """La franja con flechas: 1 de ancho por 3,2 de largo, todo por s (pareja, para que Godot no la tuerza)."""
    u = lim((t - t0)/.25)*(1 - lim((t - t1)/.16)); return {f'FxMarcaL{k}': dict(p=V(*p), g=(0, yaw, 0), s=max(.002, s*u*(1 + .03*math.sin(t*20))))} if u > 0 else {}
def chispas(t, t0, c, n=8, n0=0, fuerza=2.0, dura=.6, tam=1.0, sub=.9):
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(n): a = TAU*i/n + .4*(i % 2); r = fuerza*dura*(1 - (1 - u)**2.2)*(.7 + .3*(i % 3))*.6; out[f'FxChispa{(n0 + i) % 10}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*r, sub*(.3 + .4*(i % 3))*(1 - (1 - u)**2) - .5*u*u, math.cos(a)*r), g=(0, 160*u, 40*i), s=tam*math.sin(math.pi*min(1, u + .12))**.6)
    return out
def saltan(pieza, total, t, t0, c, n=10, n0=0, fuerza=2.4, dura=.9, abre=1.0, tam=1.0, semi=0, g=8.0, dire=(0, 0, 0)):
    """Pedazos que saltan en ronda, giran y caen."""
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .3*math.sin(i*5.1); f = fuerza*(.70 + .6*((i*37 + semi*13) % 10)/10); v = V(math.sin(a)*abre*(.6 + .6*(i % 2)), f, math.cos(a)*abre*(.6 + .6*(i % 2))) + V(*dire); p = np.asarray(c, float) + v*u - V(0, .5*g*u*u, 0)
        if p[1] < .03: p[1] = .03
        out[f'{pieza}{(n0 + i) % total}'] = dict(p=p, g=(300*u + 60*i, 200*u, 90*i), s=tam*(.8 + .3*(i % 3))*lim((dura - u)*6)*lim(u*30 + .3))
    return out
def trozos(t, t0, c, n=12, **k): return saltan('FxTrozo', 12, t, t0, c, n, **k)
def copos(t, t0, c, n=10, n0=0, R=.5, dura=1.4, cae_=.55, tam=1.0, alto=.2):
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(n): a = 2.4*i; r = R*(.35 + .65*((i*7) % 10)/10)*(.6 + .4*min(1, u*3)); out[f'FxCopo{(n0 + i) % 12}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*r + .04*math.sin(u*9 + i), alto*math.sin(math.pi*min(1, u*2))*(.5 + .5*(i % 2)) - cae_*u, math.cos(a)*r), g=(20*math.sin(u*8 + i), 60*i, 200*u), s=tam*lim(u*9)*lim((1 - u)*4))
    return out
def puff(t, t0, c, n0=0, n=6, tam=1.0, abre=.35, dura=.6, alto=.14, semi=0): return polvo(t, t0, np.asarray(c, float), n0, n, abre, tam, dura, alto, semi)
def vapor(t, t0, c, n=4, n0=0, tam=.8, dura=1.0, sube_=.45, cada=.10, abre=.12):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: out[f'FxVapor{(n0 + i) % 8}'] = dict(p=np.asarray(c, float) + V(abre*math.sin(i*2.4 + 3*u), sube_*u, abre*.5*math.cos(i*2.4)), g=(0, 60*u + 40*i, 30*u), s=max(.002, tam*(.4 + .8*u)*lim(u*8)*lim((1 - u)*3)))
    return out
def grieta(t, t0, t1, c, s=1.0): return {'FxGrieta': dict(p=V(*c) + V(0, .004, 0), s=s*lim((t - t0)*14 + .05)*lim((t1 - t)*3))} if t0 < t < t1 else {}
def sudor(t, a, b, n=2, c=(-.20, 1.42, .20)):
    def f(e):
        o = {}
        if a < t < b:
            for i in range(n): u = ((t - a)/.45 + i/n) % 1.0; g = (-1)**i; o[f'FxSudor{i}'] = dict(p=en_cab(e, (g*(abs(c[0]) + .16*u), c[1] - .30*u*u + .09*math.sin(math.pi*u), c[2])), g=(0, 0, -g*40), s=1.2*math.sin(math.pi*u))
        return o
    return f
def en_mundo_gramo(x, z, yaw=0.0, y=0.0): return mu((x, y, z), (0, yaw, 0))
def hoyo_(t, a, b, c=(0, 0, -.60), s=1.0): return {'FxHoyo': dict(p=V(*c), s=s*K(t, (a, .3), (a + .08, 1.12, 'd'), (a + .16, 1.0))*lim((b - t)*4))} if a < t < b else {}

# ------------------------------------------------------------------------------ reposos
T_IDLE = 6.0
def p_idle(t):
    """Tranquilo, con una montaña a la espalda. Se la acomoda de un saltito, como quien se acomoda la mochila, y Gramo rebota arriba del moño.
    La nubecita da una vuelta entera alrededor del pico."""
    b = resp(t, 3.0); s = seno(t, 6); ac = pulso(t, 3.05, 3.30, 3.44, 3.70); sa = campana(t, 3.50, .16); ca = campana(t, 3.72, .13); bo = pulso(t, .8, 1.2, 1.9, 2.3); pi = pulso(t, 4.5, 4.7, 5.3, 5.5)
    return q_(respira=b, raiz=(.010*s, -.008*b - .040*ac + .075*sa - .030*ca, 0), aplasta=1 - .035*ac + .04*sa - .04*ca, cadg=(3*ac, 2*s, 1.6*s), pecho=(6*ac - 5*sa + 1.2*b, -2*s, -1.0*s), cab=(-4*bo + 6*ac - 3*sa - 1.5*b, 10*seno(t, 6, .1) - 5*bo, 3*bo - 1.5*s), pies=dict(D=pie(x=.030, y=.040*sa, z=.015, giro_=14, talon=12*sa), I=pie(x=-.030, y=.040*sa, z=-.010, giro_=-16, talon=12*sa)),
              manos=dict(D=CORREA['D'], I=mv(t, CADERA_['I'], (2.75, 3.10, CORREA['I']), (3.95, 4.35, CADERA_['I']))), puno=(.75, .20 + .55*pulso(t, 2.95, 3.15, 3.95, 4.2)), boca=26*bo + 5*sa, parp=tuple(.16 + .70*bo + .5*ac + parpadea(t, .35, 4.3, 5.6) for _ in 'DI'), cejas=((.004 + .020*bo - .006*ac, -4 - 6*bo),)*2, mira=(8*seno(t, 6, .1), 2*bo), orejas=((4*sa, 0), (4*sa + 8*campana(t, 5.0, .12), 0)), nube=t/T_IDLE,
              gramo=dict(brazos=((28 + 6*seno(t, 1.5)*(1 - pi) + 20*sa, 130*pi), (28 + 60*sa, 0)), salta=.10*campana(t, 3.62, .17), aplasta=1 + .02*math.sin(TAU*t/1.5) - .16*ac + .12*sa - .2*campana(t, 3.80, .08), cab=(-6*pi, 14*seno(t, 3) - 20*bo, 0), ojos='cierra' if 3.42 < t < 3.82 else 'abre', boca=1.0*(pi > .5) + .9*(3.45 < t < 3.8), pies=(-14*max(0, math.sin(TAU*2*t))*(t < 2.8), 0)), fx=junta(puff(t, 3.72, (0, .02, .02), 0, 6, .8, .34), copos(t, 3.70, (-.10, 1.50, -.50), 7, 0, .40, 1.4, 1.0)))

T_GUA = 2.4
def p_guardia(t):
    """La postura de sumo: caderas abajo, rodillas afuera, palmas al frente, meciéndose de un pie al otro como una campana."""
    b = resp(t, 1.2); s = seno(t, 2.4); c = seno(t, 1.2, .25)
    return g_(respira=.4 + .5*b, raiz=(.034*s, -.070 - .012*b, .010), cadg=(9, 3*s, 2.4*s), pecho=(9 + 1.5*b, -3*s, -3.0*s), cab=(-15 - 1.5*b, 8 + 1*s, 1.4*s), manos=dict(D=dict(FRENTE['D'], p=su(FRENTE['D']['p'], (0, .020*s, .018*c))), I=dict(FRENTE['I'], p=su(FRENTE['I']['p'], (0, -.020*s, -.018*c)))), parp=(.10 + parpadea(t, 1.7),)*2, puno=(.10 + .06*c, .10 - .06*c), orejas=((6, 0), (6, 0)), gramo=dict(brazos=((10, 118 + 14*seno(t, 1.2)), (40, 10)), giro=(0, 0, 4*s), cab=(4, -8, 0), aplasta=1 + .03*math.sin(TAU*t/.6)))

LUGARES = ('monte', 'piedra')
def _funde(a, b, w, k=None):
    """Mezcla dos posturas: números y listas se interpolan; lugares y manos se mezclan con peso, cada uno en su espacio."""
    if k in LUGARES:
        if a is None and b is None: return None
        ca = lugar('pecho', tuple(CASA)); x, y = (ca if q is None else q for q in (a, b)); return [(q[0]*(1 - w), q[1]) for q in _lista(x)] + [(q[0]*w, q[1]) for q in _lista(y)] if k == 'monte' else (b if b is not None else a)
    if k == 'manos': return {n: [(q[0]*(1 - w), q[1]) for q in _lista(a[n])] + [(q[0]*w, q[1]) for q in _lista(b[n])] for n in b}
    if k == 'pies': return pasa(a, b, w)
    if k == 'gramo':
        x, y = dict(GRA0), dict(GRA0); x.update(a); y.update(b); r = {n: (_funde(x[n], y[n], w) if n not in ('lugar', 'ojos') else None) for n in GRA0}; r['lugar'] = y['lugar'] if y['lugar'] is not None else x['lugar']; r['w'] = (0 if x['lugar'] is None else x['w'])*(1 - w) + (0 if y['lugar'] is None else y['w'])*w; r['ojos'] = y['ojos'] if w > .5 else x['ojos']; return r
    if k in ('fx', 'final'): return b
    if k == 'girar' and (isinstance(a, np.ndarray) or isinstance(b, np.ndarray)): return mezcla_giro(mat(a), mat(b), w)
    if k == 'viento': f = lambda q: np.asarray(q, float) if np.ndim(q) else V(0, 0, -float(q)); return tuple(f(a)*(1 - w) + f(b)*w)
    if isinstance(b, dict) and isinstance(a, dict) and 'monte' in b and (a['monte'] is None) != (b['monte'] is None):          # el que no la trae, la tiene en la espalda y del tamaño que diga montana (en Guardia, escondida)
        en_casa = lambda q: q if q['monte'] is not None else {**q, 'monte': lugar('pecho', tuple(CASA), s=max(.002, q['montana']))}; a, b = en_casa(a), en_casa(b)
    if isinstance(b, dict) and isinstance(a, dict): return {n: (_funde(a[n], v, w, n) if n in a else v) for n, v in b.items()}
    if isinstance(b, (int, float)) and isinstance(a, (int, float)) and not isinstance(b, bool): return a*(1 - w) + b*w
    if isinstance(b, (tuple, list, np.ndarray)) and isinstance(a, (tuple, list, np.ndarray)) and len(a) == len(b): return type(b)(_funde(x, y, w) for x, y in zip(a, b)) if not isinstance(b, np.ndarray) else np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w
    return b if w > .5 else a
CASA = V(0, .900, -.330)          # dónde va la montaña en la espalda
def desde(f, base, entra=.0, sale=.0, T=None, base2=None):
    """Que el clip salga de un reposo (Idle o Guardia) y vuelva a él (o a base2) sin salto. El reposo sigue andando mientras se mezcla."""
    TB = DURA[base]; fin = base2 or base; TF = DURA[fin]
    def g(t):
        p = f(t)
        if entra and t < entra: return _funde(base(t % TB), p, suave(t/entra))
        if sale and T and t > T - sale: return _funde(fin((t - T) % TF), p, suave((T - t)/sale))
        return p
    g.__doc__ = f.__doc__; g.previo = (base, TB); g.vuelve = (fin, TF) if sale else None; return g
DURA = {p_idle: T_IDLE, p_guardia: T_GUA}


# ------------------------------------------------------------------------------ gracias
GP = V(-.66, 0, .46)          # donde entrena Gramo, en el piso
def salto_g(t, a, b, p, q, alto=.35):
    """Gramo salta de un lugar del mundo a otro."""
    u = lim((t - a)/(b - a)); return mz(V(*p), V(*q), u) + V(0, 4*alto*u*(1 - u), 0)
def en_mono(e=None): return V(0, 1.620, .042)
T_PES = 7.2
def p_pesas(t):
    """Se saca la montaña con una mano y hace pesas, bostezando. Abajo Gramo hace lo mismo con una piedrita: no la mueve. Tonelada lo mira, da un
    golpecito con el pie, la piedrita salta... y Gramo cree que la levantó. Le dura un segundo."""
    sac = K(t, (.20, 0), (.95, 1)); gua = K(t, (5.95, 0), (6.60, 1)); ar = sac*(1 - gua); rep = [K(t, (a, 0), (a + .26, 1), (a + .62, 0)) for a in (1.02, 1.86, 2.70)]; ba = max(rep); bo = pulso(t, 1.9, 2.15, 2.75, 3.05); mi = pulso(t, 3.30, 3.60, 5.55, 5.85); pat = pulso(t, 3.72, 3.92, 3.96, 4.04); pum = campana(t, 4.06, .09); ho = pulso(t, 4.22, 4.42, 4.98, 5.12); ay = pulso(t, 5.12, 5.22, 5.55, 5.80); dormir = .5*bo
    H = V(.560, 1.470 - .27*ba - .03*pum, .0); MO = mu(H + V(.14, .420, .180), (0, 0, 0)); MA = [(1 - sac if t < 3 else gua, pe(tuple(CASA))), (sac if t < 3 else 1 - gua, MO)] if 0 < ar < 1 else (MO if ar >= 1 else None)
    if MA is not None and ar < 1: MA = MA + [] ; arco = math.sin(math.pi*ar)*.34; MA = [(w, dict(l, p=tuple(np.asarray(l['p']) + V(arco, arco*.6, 0)))) for w, l in MA]
    fz = pulso(t, 1.30, 1.45, 1.95, 2.02) + pulso(t, 2.40, 2.55, 3.30, 3.40) + pulso(t, 3.60, 3.70, 4.06, 4.08); cu_ = pulso(t, 2.0, 2.08, 2.30, 2.42); tr = temb(t, 19)*fz
    up = K(t, (4.06, 0), (4.20, 1, 'd'), (4.98, 1), (5.12, 0, 'a')); pl = pulso(t, 5.10, 5.16, 5.52, 5.62); q0 = en_mono()
    if t < 1.02: gp, w = salto_g(t, .48, .98, q0, GP, .30), lim((t - .46)/.06); w = 1.0 if t > .48 else 0.0
    elif t < 5.95: gp, w = GP + V(.004*tr, 0, 0), 1.0
    else: gp, w = salto_g(t, 6.02, 6.62, GP, q0, .55), 1.0 if t < 6.62 else 0.0
    GR = dict(lugar=mu(gp, (0, 20 if 1.0 < t < 5.95 else 0, 0)), w=w, giro=(26*fz - 78*cu_ + 0*pl, 0, 3*tr), aplasta=1 - .62*pl + .05*up - .10*fz + .12*campana(t, .72, .2), brazos=((18*(1 - up), 62*fz*(1 - up) + 172*up), (18*(1 - up), 62*fz*(1 - up) + 172*up)) if 1.02 < t < 5.4 else ((60, 0), (60, 0)), ojos='cierra' if fz > .3 or pl > .2 else ('risa' if ho > .3 else 'abre'), boca=.9*(fz > .3) + .9*(ho > .3) + .8*cu_, cab=(-10*ho, 0, 0), pies=(60*cu_, 60*cu_), paleta=1 - lim(pulso(t, 1.0, 1.1, 5.7, 5.9)))
    py = .032 + .001*tr + (.185 + .012*temb(t, 11)*ho)*up*(1 - pl) + .10*campana(t, 4.10, .05)*0 + .035*pl; PI = mu(V(gp[0], py, gp[2] + .085*(1 - up) + .0*pl) if t < 5.95 else V(GP[0], .032, GP[2] + .10), (30*up, 40*t*0, 0), lim((t - 1.0)*12)*lim((6.2 - t)*8))
    return q_(respira=.5 + .5*seno(t, 1.7), raiz=(-.012*ar, -.020*ba - .03*pum - .03*pat*0, 0), cadg=(0, 0, -2.5*ar - 5*pat), pecho=(-4*ar + 7*mi, 6*mi, -5*ar), cab=(-8*bo + 20*mi, -8*ar + -26*mi, 5*ar - 2*mi), manos=dict(D=mv(t, CORREA['D'], (.10, .35, palma_en(1, (.30, .78, -.30), (0, .1, -1), (-.2, 1, 0), codo=(1.2, .1, -1))), (.40, .95, palma_en(1, tuple(H), (.6, .2, -.7), (0, 1, 0), 'mundo', codo=(1, .1, -.3))), (6.25, 6.62, CORREA['D'])), I=mv(t, CADERA_['I'], (1.88, 2.14, palma_en(-1, (-.09, 1.075, .47), (.75, .45, .1), (.1, .35, -1), codo=(1, -.5, .2))), (2.80, 3.10, CADERA_['I']))), puno=(.35 + .4*(1 - ar), .15 + .2*bo),
              pies=dict(D=pie(x=.05, z=.0, giro_=18), I=pie(x=-.030 - .02*pat, y=.085*pat, z=-.010 + .10*pat, giro_=-16, talon=-16*pat)), boca=30*bo + 14*ho + 7*ay, parp=(.16 + .74*bo + parpadea(t, .5, 3.4, 5.9) - .1*mi + .75*ay,)*2, feliz=(.95*ho,)*2, mira=(-22*mi, -14*mi), cejas=((.004 + .018*bo + .022*mi + .02*ay, -4 - 8*mi),)*2, monte=MA, montana=1.0, nube=t/T_PES, gramo=GR, piedra=PI if 1.0 < t < 6.2 else None,
              fx=junta(puff(t, 4.06, (-.30, .02, .12), 0, 5, .7, .26), brillos(t, 4.28, GP + V(0, .30, .06), 5, 0, .20, .5, .10, .9), sudor(t, 1.4, 1.9, 0), puff(t, 5.13, GP, 5, 4, .45, .14), copos(t, 1.30, (.40, 2.1, -.2), 6, 0, .5, 1.3, 1.6), copos(t, 2.95, (.40, 2.1, -.2), 6, 6, .5, 1.3, 1.6)))

T_TE = 5.8
def p_te(t):
    """El té. Trae su tacita con dos dedos, la huele, da un sorbito finísimo... y crac. Mira para un lado, mira para el otro, esconde los pedazos
    atrás y silba. Gramo lo vio todo."""
    tr = pulso(t, .10, .38, .45, .80); al = pulso(t, .55, .95, 4.10, 4.40); so = pulso(t, 1.70, 2.00, 2.40, 2.70); fe = pulso(t, 1.05, 1.25, 1.55, 1.72) + pulso(t, 2.62, 2.80, 3.02, 3.06); hu = campana(t, 1.35, .28); cr = 3.06; hel = pulso(t, cr, cr + .04, 3.55, 3.75); lad = K(t, (3.55, 0), (3.72, 1), (3.95, 1), (4.10, -1), (4.36, -1), (4.55, 0)); es = pulso(t, 4.20, 4.46, 5.30, 5.62); si = pulso(t, 4.55, 4.70, 5.25, 5.40)
    C_ = lambda y, z, x=.06: palma_en(1, (x + .075, y, z), (-.75, .15, .55), (-.55, .05, -.85), codo=(1.25, -.2, .1)); AT = palma_en(1, (.330, .560, -.330), (-.6, -.5, -.4), (-.3, 0, 1), codo=(1.2, .2, -1)); AI = palma_en(-1, (-.330, .560, -.330), (.6, -.5, -.4), (.3, 0, 1), codo=(1.2, .2, -1))
    def fx(e):
        o = {}; c = e._en('D')[1]((-.060, .010, .095))
        if .42 < t < cr: k = 1.55*lim((t - .42)*9); o['FxTaza'] = dict(p=c, g=(-30*so, 0, 0), s=k); 
        if cr <= t < 4.4:
            q = recuerda(e, 'te', t, cr, lambda: c)
            for i, (n, g) in enumerate((('FxTazaA', 1), ('FxTazaB', -1))): r = vuela(t, cr, q, (g*.55, .9, .25), 9, .35, .05, (300*g, 160, 200*g)); o[n] = dict(p=r[0], g=r[1], s=1.55*lim((4.4 - t)*5))
        return o
    v0 = lambda e: e._en('D')[1]((-.060, .080, .095))
    return q_(respira=.6 - .6*si, raiz=(0, -.012*al, 0), pecho=(3*al - 4*so, 5*al, 0), cab=(6*al - 14*so + 10*hu - 9*si, 6*al*(1 - es) + 34*lad - 10*es, 5*fe - 6*so + 5*si), manos=dict(D=mv(t, CORREA['D'], (.08, .36, AT), (.48, .92, C_(.98, .52)), (1.12, 1.30, C_(1.08, .50)), (1.66, 1.98, C_(1.180, .455, .03)), (2.44, 2.76, C_(.98, .52)), (4.12, 4.44, AT), (5.35, 5.70, CORREA['D'])), I=mv(t, CADERA_['I'], (.60, .95, palma_en(-1, (-.10, .84, .52), (.8, .1, .3), (0, 1, 0), codo=(1.1, -.4, .1))), (3.10, 3.3, palma_en(-1, (-.16, .86, .54), (.8, .1, .3), (0, 1, 0), codo=(1.1, -.4, .1))), (4.12, 4.44, AI), (5.35, 5.72, CADERA_['I']))), puno=(.55 + .35*pulso(t, cr - .03, cr, 3.3, 3.5), .15),
              boca=7*so + 10*hel + 7*si, feliz=(.95*fe*(1 - hel),)*2, parp=(.16 + .55*so - .12*hel + .3*hu, .16 + .55*so - .12*hel + .3*hu), pup=1 - .38*hel, mira=(10*al*(1 - lim(abs(lad))) - 12*hel + 24*lad, -12*al*(1 - es) + 4*so + 16*si - 6*hel), cejas=((.004 + .016*fe + .040*hel + .03*so + .02*si, -8 - 14*hel),)*2, orejas=((-6*hel, 0),)*2, nube=t/T_TE, gramo=dict(brazos=((28, 150*pulso(t, 4.62, 4.72, 5.2, 5.4)*(.8 + .2*temb(t, 5))), (28 + 100*hel, 0)), giro=(12*al, 0, 0), cab=(16*al - 8*hel, 24*lad, 0), boca=1.0*(hel > .4) + 1.0*(4.7 < t < 5.2), ojos='abre' if t < 4.65 else 'cierra', salta=.05*campana(t, 3.12, .10)),
              fx=junta(fx, lambda e: vapor(t, .95, v0(e), 3, 0, .42, .8, .30, .16, .04), chispas(t, cr, (.06, .98, .55), 5, 0, 1.0, .4, .6) if t < cr + .5 else {}, saltan('FxTrozo', 12, t, cr, (.06, .98, .55), 0), lambda e: {f'FxCopo{i}': dict(p=en_cab(e, (.02 + .30*u, 1.22 + .30*u + .04*math.sin(9*u), .42 + .10*u)), s=.0021) for i in range(1) for u in [0]}))

T_RIT = 6.4
def p_ritual(t):
    """El saludo antes de pelear: dos palmadas, la pierna arriba, arriba... y pisotón. Después tira un puñado de nieve al cielo para la suerte y le cae
    entero a Gramo."""
    H = (.96, 1.36); ab = pulso(t, .10, .45, 1.55, 1.85); ap = [K(t, (h - .22, 0), (h, 1, 'a'), (h + .06, 1), (h + .24, 0)) for h in H]; a_ = max(ap); pi = pulso(t, 1.80, 2.42, 2.66, 2.84); pu = campana(t, 2.88, .12); ba = pulso(t, 2.84, 2.92, 3.10, 3.45); to = pulso(t, 3.30, 3.60, 3.78, 3.96); ti = K(t, (3.78, 0), (4.00, 1, 'a'), (4.55, 1), (4.95, 0)); en = pulso(t, 4.62, 4.70, 5.25, 5.32); mi = pulso(t, 4.80, 5.0, 5.8, 6.1)
    AP = lambda l: palma_en(sg[l], (sg[l]*(.42 - .395*a_), .98, .50), (0, .35, 1), (-sg[l], 0, .15), codo=(1.1, -.3, -.3))
    MUS = lambda l: palma_en(sg[l], (sg[l]*(.40), .50 + .02*pi, .22), (-sg[l]*.4, -.5, .8), (-sg[l]*.3, -1, -.2), codo=(1.2, .2, -.6))
    return q_(respira=.4 + .6*ti*(t < 4.2), raiz=(.185*pi, -.030*ab - .050*ba + .010*pi - .06*to, 0), girar=(0, 0, -27*pi), cadg=(4*ba + 10*to, 0, 0), aplasta=1 - .06*pu, pecho=(4*ab*0 + 10*ba + 16*to - 9*ti, 0, 5*pi), cab=(-6*ba - 8*to - 22*ti*(1 - mi) + 0*mi - 24*mi, 0, 17*pi - 4*mi), rodillas=.35 + .9*lim(pi + ba + to),
              manos=dict(D=mv(t, CORREA['D'], (.08, .42, AP('D')), (1.62, 1.95, MUS('D')), (3.18, 3.50, palma_en(1, (.26, .55, .56), (-.2, -.5, 1), (-.2, 1, .2), codo=(1.1, 0, -.4))), (3.76, 4.0, ARRIBA('D', .34, 1.55, .25)), (4.75, 5.05, CUELGA['D']), (5.8, 6.15, CORREA['D'])), I=mv(t, CADERA_['I'], (.08, .42, AP('I')), (1.62, 1.95, MUS('I')), (3.20, 3.55, CADERA_['I']))), puno=(.15 + .5*to*(t < 3.9) + .5*(t > 5.9), .12),
              pies=dict(D=pie(x=.05 + .04*lim(pi + ba), z=.0, giro_=24), I=pie(x=-.05 - .46*pi - .06*ba, y=.62*pi, z=.04 + .06*pi, giro_=-24 - 10*pi, ladeo=-52*pi, talon=4*pi)), parp=(.10 + .12*pi + parpadea(t, .3, 4.9, 5.4),)*2, ceno=(12*lim(ab + pi)*(t < 3.3),)*2, boca=12*pu + 10*ti*(1 - mi) + 6*mi, mira=(0, 10*ti*(1 - mi) + 16*mi), cejas=((.004 + .016*mi, 10*lim(ab + pi)*(t < 3.3) - 10*mi),)*2, nube=t/T_RIT,
              gramo=dict(brazos=((28 + 50*a_*0 + 30*pi, 90*ab*(1 - a_) + 70*a_), (28 + 30*pi, 90*ab*(1 - a_) + 70*a_)) if t < 4.7 else ((28 + 90*abs(temb(t, 6))*pulso(t, 5.25, 5.3, 5.6, 5.7), 120*pulso(t, 5.6, 5.7, 6.0, 6.2)), (28 + 90*abs(temb(t, 6))*pulso(t, 5.25, 5.3, 5.6, 5.7), 0)), giro=(0, 0, 14*pi + 10*temb(t, 8)*pulso(t, 5.22, 5.28, 5.55, 5.7)), pies=(0, -50*pi), salta=.10*campana(t, 2.98, .12), aplasta=1 - .35*en, ojos='cierra' if en > .2 else 'abre', boca=1.0*(t > 5.6 and t < 6.1)),
              fx=junta(*[brillos(t, h, (0, .98, .62), 4, i, .22, .4, .04, .9) for i, h in enumerate(H)], *[copos(t, h, (0, 1.0, .55), 5, 6*i, .35, .8, .5) for i, h in enumerate(H)], puff(t, 2.88, (-.42, .02, .06), 0, 8, 1.1, .5), onda(t, 2.88, (-.36, 0, .06), 1.0, .5, .8), grieta(t, 2.88, 4.3, (-.36, 0, .10), .55), copos(t, 4.00, (.10, 2.30, .15), 12, 0, .75, 1.9, 1.5), lambda e: {f'FxPolvo{8 + i}': dict(p=e.pos['Gramo'] + V((-.05, .05, 0, 0)[i], (.05, .05, .13, .20)[i] + max(0, 4.66 - t)*2.6, (.03, .03, .02, -.01)[i]), g=(0, 40*i, 0), s=(.78, .74, .78, .55)[i]*lim((t - 4.35)*12)*lim((5.34 - t)*14)) for i in range(4)} if 4.35 < t < 5.36 else {}, copos(t, 5.30, (0, 1.75, .1), 6, 0, .35, .8, .7)))

T_TRA = 5.0
def p_trampolin(t):
    """Se ríe a carcajadas y la panza le bota. Gramo no se aguanta: se tira de cabeza y la usa de cama elástica, con mortal y todo."""
    re = pulso(t, .10, .40, 3.55, 3.95); at = pulso(t, .10, .55, 3.05, 3.45); ri = abs(math.sin(TAU*2.6*t)); B = (1.30, 1.86, 2.56); hi = [campana(t, b + .07, .10) for b in B]; h = max(hi); fin = pulso(t, 3.40, 3.60, 4.20, 4.55); L_ = 3.42
    p0 = V(0, 1.600, -.12); pb = V(0, .860, .470); p1 = en_mono()
    if t < .72: gp, w, rot = p0, 0.0, 0.0
    elif t < B[0]: u = (t - .72)/(B[0] - .72); gp = mz(p0, pb, u) + V(0, 4*.42*u*(1 - u), .10*math.sin(math.pi*u)); w, rot = 1.0, 150*suave(u)
    elif t < B[1]: u = (t - B[0])/(B[1] - B[0]); gp = pb + V(.05*math.sin(math.pi*u), 4*.42*u*(1 - u) - .05*hi[0], 0); w, rot = 1.0, 150 + 210*suave(u)
    elif t < B[2]: u = (t - B[1])/(B[2] - B[1]); gp = pb + V(0, 4*.66*u*(1 - u) - .05*hi[1], 0); w, rot = 1.0, 360*suave(u)
    elif t < L_: u = (t - B[2])/(L_ - B[2]); gp = mz(pb, p1 + V(0, .0, .0), u) + V(0, 4*.62*u*(1 - u) - .05*hi[2]*(u < .2), 0); w, rot = 1.0, 720*suave(min(1, u*1.05))
    else: gp, w, rot = p1, 0.0, 0.0
    PAL = pulso(t, 3.55, 3.70, 4.10, 4.35); c_ = abs(math.sin(TAU*2.4*(t - 3.6)))*PAL
    return q_(respira=.3 + .7*ri*re, raiz=(0, -.014*ri*re - .02*at, .05*at), girar=(-13*at + 2*ri*re, 0, 0), pecho=(-3*at, 0, 0), cab=(-6*at + 10*ri*re*0 + 8*lim(sum(hi)) + 6*at, 0, 3*math.sin(TAU*1.3*t)*re), panza=.035*ri*re - .13*h + .05*sum(campana(t, b + .22, .10) for b in B), manos=dict(D=mv(t, CORREA['D'], (.12, .45, PANZA_M['D']), (.62, .90, mano((.62, .80, .16), codo=(1, 0, -.6), g=palma(1, (.5, .2, 1), (0, 1, 0)))), (3.40, 3.62, palma_en(1, (.16 - .12*c_, 1.02, .52), (0, .5, 1), (-1, 0, .1))), (4.25, 4.60, CORREA['D'])), I=mv(t, CADERA_['I'], (.12, .45, PANZA_M['I']), (.62, .90, mano((-.62, .80, .16), codo=(1, 0, -.6), g=palma(-1, (-.5, .2, 1), (0, 1, 0)))), (3.40, 3.62, palma_en(-1, (-.16 + .12*c_, 1.02, .52), (0, .5, 1), (1, 0, .1))), (4.25, 4.65, CADERA_['I']))), puno=(.12 + .6*(t > 4.4), .12),
              boca=(16 + 12*ri)*re + 10*fin, feliz=(.95*lim(re*1.2),)*2, cejas=((.024*re, -10*re),)*2, orejas=((4*ri*re, 0),)*2, nube=t/T_TRA, gramo=dict(lugar=mu(gp), w=w, giro=(rot % 360 if w else 0, 0, 0), aplasta=1 - .35*lim(sum(hi)) + .14*lim(2*sum(campana(t, b + .28, .2) for b in B)) - .15*campana(t, L_ + .05, .08), brazos=((90, 60), (90, 60)) if w else ((28 + 120*fin, 0), (28 + 120*fin, 0)), ojos='risa' if t < 4.3 else 'abre', boca=1.0*(.7 < t < 4.2)), fx=junta(brillos(t, L_ + .05, (0, 1.86, .15), 5, 0, .26, .55, .06, 1.0), *[copos(t, b, (0, .80, .52), 4, 4*i, .30, .6, .4) for i, b in enumerate(B)]))

T_DOR = 4.4
def p_duerme(t):
    """Siesta: sentado, con la montaña de respaldo. El globo del ronquido se infla y se desinfla y Gramo duerme en la panza, que sube y baja como un bote."""
    b = resp(t, 2.2); R = V(0, -.250, .10)
    return q_(respira=1.1*b, panza=.05*b, raiz=tuple(R), girar=(-15, 0, 0), eje=(0, .42, 0), pecho=(4 + 2*b, 0, 0), cab=(24 - 6*b, 4, 9), manos=dict(D=dict(mano((.52, .40, .24), codo=(1, -.2, -.6), g=palma(1, (.3, -.6, 1), (0, -1, 0)))), I=palma_en(-1, (-.25, .700, .440), (.75, -.25, .3), (.25, 0, -1), codo=(1.2, -.3, -.2))), puno=(.35, .15), pies=dict(D=pie(x=.10, y=.02, z=.42, talon=-68, giro_=20), I=pie(x=-.10, y=.02, z=.40, talon=-64, giro_=-24)), rodillas=1.1, parp=(1, 1), boca=5 + 9*b, cejas=((.010, -10),)*2, mira=(0, -6), orejas=((-4, 6), (-4 + 14*campana(t, 3.1, .10), 6)),
              monte=mu((.02, .435, -.40), (-4, 0, 0)), nube=t/T_DOR, gramo=dict(lugar=lugar('Panza', (.10, .900 + .012*b, .455), (0, 0, 0)), giro=(-62, 0, -14), brazos=((50, 20), (50, 20)), ojos='risa', pies=(30, 30), paleta=0.0, boca=.5*b), fx=junta(zetas(t, 4.4, (.20, 1.24, .30)), lambda e: {'FxMoco': dict(p=en_cab(e, (.045, 1.235, .370)) - V(0, .05, -.03)*(.2 + 1.0*b), g=(0, 0, 0), s=.22 + .95*b)}))


# ------------------------------------------------------------------------------ marchas
def pata(u, a, alto=.08, duty=.60, tal=22):
    """Un paso: u (0 a 1) da (z, y, talón). Pisa de +a a -a y vuelve por el aire."""
    u = u % 1.0
    if u < duty: q = u/duty; return a - 2*a*q, 0.0, tal*max(0, (q - .72)/.28)
    q = (u - duty)/(1 - duty); return -a + 2*a*suave(q), alto*math.sin(math.pi*q), tal*(1 - q)*(1 - q) - .8*tal*math.sin(math.pi*q)*q
T_CAM, A_CAM = 1.4, .155
def p_caminar(t):
    """Pasea con la montaña a cuestas: cada paso retumba, la panza va por su cuenta y Gramo marca el ritmo con la paleta."""
    u = t/T_CAM; zD, yD, tD = pata(u, A_CAM, .075); zI, yI, tI = pata(u + .5, A_CAM, .075); s = math.sin(TAU*(u + .08)); d = abs(math.sin(TAU*(u - .04)))
    return q_(raiz=(.040*s, -.026 + .030*d, 0), cadg=(3, -7*math.cos(TAU*u), 3.6*s), pecho=(4, 8*math.cos(TAU*u), -5.0*s), cab=(-6 + 2*d, -4*math.cos(TAU*u), 2.6*s), pies=dict(D=pie(x=.045, z=zD, y=yD, talon=tD, giro_=14), I=pie(x=-.045, z=zI, y=yI, talon=tI, giro_=-14)), manos=dict(D=CORREA['D'], I=mano((-.60 + .03*s, .60 + .02*d, .10 + .19*math.cos(TAU*u)))), puno=(.75, .45), parp=(.16 + parpadea(t, .9),)*2, viento=(0, 0, -.25), nube=u, gramo=dict(brazos=((14, 70 + 60*max(0, math.sin(2*TAU*u))), (36, 0)), giro=(0, 0, -4*s), aplasta=1 + .05*math.sin(2*TAU*u), pies=(-20*max(0, math.sin(TAU*u)), -20*max(0, -math.sin(TAU*u)))),
              fx=junta(puff(t, .02, (.30, .02, .16), 0, 4, .55, .2, .45), puff(t, T_CAM/2 + .02, (-.30, .02, .16), 4, 4, .55, .2, .45)))
T_ACE, A_ACE = 1.2, .105
def p_acecha(t):
    """Avanza en guardia como los luchadores: sin despegar casi los pies del piso, con las palmas empujando de a una."""
    u = t/T_ACE; zD, yD, tD = pata(u, A_ACE, .022, .62, 8); zI, yI, tI = pata(u + .5, A_ACE, .022, .62, 8); s = math.sin(TAU*(u + .08)); c = math.cos(TAU*u)
    return g_(raiz=(.034*s, -.085 + .010*abs(s), .03), cadg=(11, -6*c, 2.4*s), pecho=(11, 9*c, -3*s), cab=(-19, 8 - 3*c, 1.6*s), pies=dict(D=pie(x=.110, z=.03 + zD, y=yD, talon=tD, giro_=26), I=pie(x=-.110, z=-.03 + zI, y=yI, talon=tI, giro_=-28)), manos=dict(D=dict(FRENTE['D'], p=su(FRENTE['D']['p'], (0, .02*c, -.095*c))), I=dict(FRENTE['I'], p=su(FRENTE['I']['p'], (0, -.02*c, .095*c)))), viento=(0, 0, -.2), gramo=dict(brazos=((10, 118 + 26*math.sin(2*TAU*u)), (40, 10)), giro=(6, 0, 3*s)), fx=junta(puff(t, .10, (.38, .01, .18), 0, 3, .35, .12, .4, .05), puff(t, .10 + T_ACE/2, (-.38, .01, .12), 3, 3, .35, .12, .4, .05)))
T_CRR, A_CRR = .70, .30
def p_correr(t):
    """¡A la carga! En cuatro patas, a galope tendido, con Gramo de jinete agarrado del moño."""
    u = t/T_CRR; c = math.cos(TAU*u); s = math.sin(TAU*u); ap = .5 + .5*math.cos(TAU*(u - .10)); P = lambda f, a=A_CRR, al=.17: pata(u + f, a, al, .42, 40)
    zD, yD, tD = P(.02, .23); zI, yI, tI = P(-.10, .23); hD, kD, _ = P(.50); hI, kI, _ = P(.38); pit = 61 + 7*s
    MA = lambda l, z, y: palma_en(sg[l], (sg[l]*.30, .055 + y, .62 + z), (0, -.35 - .5*(y > .05), 1), (0, -1, -.25), 'mundo', codo=(1.1, .35, -.5))
    return g_(raiz=(0, -.165 + .055*c, .02), girar=(pit, 0, 0), eje=(0, .58, 0), cadg=(-9*s, 0, 0), pecho=(-6 + 9*s, 0, 0), cab=(-50 - 7*s, 0, 0), aplasta=1 + .035*s, rodillas=.65, pies=dict(D=pie(x=.02, z=-.24 + zD, y=yD, talon=tD, giro_=10), I=pie(x=-.02, z=-.24 + zI, y=yI, talon=tI, giro_=-10)), manos=dict(D=MA('D', hD, kD), I=MA('I', hI, kI)), puno=(.12, .12), boca=10 + 8*c, parp=(.12, .12), orejas=((-20, 0), (-20, 0)), viento=(0, 0, -2.6), gramo=dict(lugar=None, giro=(10 + 8*s, 0, 0), brazos=((10, 130 + 30*c), (20, 60)), salta=.030*max(0, c), aplasta=1 + .10*c, ojos='abre', boca=.9, pies=(-20, -20)),
              fx=junta(puff(t, .03, (.28, .02, -.40), 0, 5, .8, .28, .42), puff(t, .36, (-.10, .02, .40), 5, 5, .7, .28, .42)))
T_RTR, A_RTR = 1.1, .085
def p_retrocede(t):
    """Un paso atrás, sin bajar las manos ni sacarte los ojos de encima."""
    u = 1 - t/T_RTR; zD, yD, tD = pata(u, A_RTR, .03, .62, 6); zI, yI, tI = pata(u + .5, A_RTR, .03, .62, 6); s = math.sin(TAU*(u + .08))
    return g_(raiz=(.030*s, -.075, -.02), cadg=(5, 0, 2.2*s), pecho=(6, 0, -3*s), cab=(-10, 8, 1.4*s), pies=dict(D=pie(x=.110, z=.05 + zD, y=yD, talon=tD, giro_=26), I=pie(x=-.110, z=-.04 + zI, y=yI, talon=tI, giro_=-28)), gramo=dict(brazos=((10, 150), (40, 100)), giro=(-6, 0, 3*s), boca=.9))


# ------------------------------------------------------------------------------ te vio: se saca el peso
AVANCE = dict(Caminar_loop=2*A_CAM/(.60*T_CAM), Acecha_loop=2*A_ACE/(.62*T_ACE), Correr_loop=2*.23/(.42*T_CRR), Retrocede_loop=-2*A_RTR/(.62*T_RTR))          # bloques por segundo
T_VIO, T_CAE, T_HOYO = 5.0, 1.62, 2.10
def p_te_vio(t):
    """¡Uno que quiere pelear! Se truena el cuello, se suelta las correas y deja caer la montaña: bum. Los dos la miran. El piso no aguanta y la
    montaña sigue de largo. Silencio... y muy abajo, otro bum. Ahora sí: está livianito."""
    su_ = pulso(t, .06, .16, .55, .75); cu1, cu2 = pulso(t, .62, .74, .84, .92), pulso(t, .90, 1.00, 1.10, 1.18); to = pulso(t, .72, 1.02, 1.28, 1.40); bum = campana(t, T_CAE + .06, .14); bum2 = campana(t, 3.12, .12); mi = pulso(t, 1.74, 1.96, 3.20, 3.42); hun = K(t, (T_HOYO, 0), (T_HOYO + .10, .10), (T_HOYO + .60, 1, 'a')); li = pulso(t, 3.42, 3.55, 4.10, 4.25); br = abs(math.sin(TAU*2.6*(t - 3.46)))*li; gu = sube(t, 4.10, 4.42); pis = campana(t, 4.46, .12)
    y = .900 - (4.5*(t - 1.31)**2 if t > 1.31 else 0); y = max(y, .435 - .02) if t < T_HOYO else .415 - 2.6*hun; MO = None if t < 1.30 else mu((0, y, -.40 - .06*lim((t - 1.31)*4)), (-5*lim((t - 1.31)*4) + 2*temb(t, 14)*pulso(t, 1.95, 2.0, 2.15, 2.3), 0, 0), 1.0 if hun < .96 else .002)
    F = lambda l: mv(t, CORREA['D'] if l == 'D' else CADERA_['I'], (.60, .92, CORREA[l]), (1.18, 1.32, palma_en(sg[l], (sg[l]*.56, 1.10, .20), (sg[l]*.6, .7, .3), (0, 0, 1), codo=(1, 0, -.6))), (1.72, 1.98, CUELGA[l]), (3.38, 3.56, mano((sg[l]*(.60 + .06*br), .62 + .10*br, .10), codo=(1, -.2, -.6))), (4.12, 4.42, FRENTE[l]))
    P0 = P_Q; pb = dict(D=pie(x=.030, y=.10*br, z=.015, giro_=14, talon=20*br), I=pie(x=-.030, y=.10*br, z=-.010, giro_=-16, talon=20*br)); PP = pb if t < 4.12 else cruza(t, pb, P_G, 4.12, 4.46, .16)
    return q_(respira=.4 + .4*seno(t, 1.1), raiz=(0, -.014 + .045*campana(t, 1.42, .14) + .085*bum - .02*campana(t, T_CAE + .22, .08) + .045*bum2 + .115*br - .060*gu - .04*pis, .010*gu), girar=(0, -12*gu, 0), aplasta=1 + .05*bum + .04*br - .05*pis, cadg=(9*gu, 0, 0), pecho=(-6*su_ + 7*to - 6*pulso(t, 1.30, 1.36, 1.6, 1.8) + 9*gu, -24*mi, 0), cab=(-6*su_ + 10*mi - 15*gu, -46*mi + 8*gu, 24*cu1 - 24*cu2 + 3*math.sin(TAU*2.6*t)*li), manos=dict(D=F('D'), I=F('I')), puno=(.75*(1 - sube(t, 1.2, 1.3)) + .15, .75*pulso(t, .8, .95, 1.2, 1.3) + .15), pies=PP, rodillas=.35 + .65*gu, parp=(.16 - .16*su_ + .4*(cu1 + cu2) - .14*mi + .0*gu + parpadea(t, 2.62, 2.86),)*2, pup=1 - .30*su_ - .30*mi, boca=12*su_ + 9*to + 10*mi*(t < 2.9) + 16*li + 10*pis, feliz=(.95*li,)*2, ceno=(16*gu + 8*to,)*2, bajo=(.25*gu,)*2, mira=(-24*mi, -10*mi), cejas=((.004 + .036*su_ + .030*mi + .02*li, -4 - 8*lim(su_ + mi) + 21*gu),)*2, orejas=((8*su_ + 6*gu, 0),)*2, montana=1.0 if t < 1.30 else 0.0, monte=MO, nube=t/6,
              gramo=dict(brazos=((28 + 60*su_ + 40*bum, 120*pulso(t, 4.2, 4.4, 9, 10) + 90*pulso(t, .75, .9, 1.25, 1.4)), (28 + 60*su_ + 60*bum + 12*gu, 0)), salta=.16*campana(t, T_CAE + .13, .16) + .10*campana(t, 3.18, .13) + .10*br, giro=(0, -110*mi, 0), aplasta=1 + .12*su_ - .2*campana(t, T_CAE + .32, .06), cab=(10*mi, 0, 0), ojos='abre' if not (T_CAE < t < T_CAE + .25 or 3.08 < t < 3.3) else 'cierra', boca=1.0*(su_ > .4) + 1.0*(t > 4.25) + .8*(T_CAE < t < T_CAE + .4)),
              fx=junta(aviso(t, .06, (0, 2.10, .10), .62), ting(t, .80, lambda e: en_cab(e, (.24, 1.16, .05)), .8, 0, .25), ting(t, 1.06, lambda e: en_cab(e, (-.24, 1.16, .05)), .8, 1, .25), puff(t, T_CAE, (0, .04, -.60), 0, 12, 1.5, .85, .8, .26), onda(t, T_CAE, (0, 0, -.60), 1.5, .55, 1.2), grieta(t, T_CAE, T_HOYO + .1, (0, 0, -.60), .85), trozos(t, T_CAE, (0, .1, -.60), 8, abre=1.3), hoyo_(t, T_HOYO, 4.78), puff(t, T_HOYO + .02, (0, .04, -.60), 0, 8, 1.0, .6, .7, .2), copos(t, 3.16, (0, .5, -.60), 7, 0, .4, .8, .2, 1.0, .5), puff(t, 4.46, (.38, .02, .10), 0, 5, .8, .3), puff(t, 4.46, (-.38, .02, .0), 5, 5, .8, .3)))

T_CAL = 4.2
def p_se_calma(t):
    """Se le pasó. Se da vuelta, mete los dos brazos en el hoyo hasta los hombros, tironea y saca la montaña como quien saca un nabo. A la espalda, y a otra cosa."""
    yw = K(t, (.08, -12), (.62, 172), (2.36, 172), (2.86, 360)); ba = pulso(t, .55, .92, 1.72, 2.02); fz = pulso(t, .98, 1.12, 1.66, 1.74); te = temb(t, 15)*fz; sac = K(t, (1.62, 0), (2.02, 1, 'd')); esp_ = K(t, (2.62, 0), (3.08, 1)); pl = campana(t, 3.16, .12); al = pulso(t, 1.72, 2.02, 2.72, 3.02); fe = pulso(t, 3.10, 3.25, 3.65, 3.95); yaw = yw if yw < 359 else 0.0; h = V(0, 0, -.60); gir = lim((t - 2.36)/.5)
    up = V(0, 1.98, -.20); C_ = mz(h + V(0, -1.35, .20), h + V(0, 1.98, .40), sac); g_y = yaw if t > .6 else 0
    MO = None if t > 3.08 else mu(C_, (0, (yaw - 180)*gir if t < 2.9 else 0, 3*te), 1.0 if t > 1.0 else .002); MO = MO if MO is None or esp_ <= 0 else [(1 - esp_, MO), (esp_, pe(tuple(CASA + V(0, .30*math.sin(math.pi*esp_), 0))))]
    GR_ = lambda l: palma_en(sg[l]*1, (sg[l]*.25, .16 + .08*te*.1, .62), (0, -1, .3), (-sg[l], 0, 0), 'cuerpo', codo=(1.1, .3, -.4))
    AR = lambda l: palma_en(sg[l], (sg[l]*.26, 1.52, .02), (0, .3, -1), (0, 1, 0), 'cuerpo', codo=(1.1, .1, .1))
    a_p = lambda s_: pie(x=-s_*.262 + s_*.330*math.cos(rad(yaw)), z=-s_*.330*math.sin(rad(yaw)), y=.05*abs(math.sin(TAU*(t - .08)/.54))*(.08 < t < .62) + .05*abs(math.sin(TAU*(t - 2.36)/.5))*(2.36 < t < 2.86), giro_=yaw + s_*20)
    PP = dict(D=a_p(1), I=a_p(-1)); PP = pasa(P_G, PP, sube(t, .05, .25)) if t < .3 else (pasa(PP, P_Q, sube(t, 2.90, 3.10)) if t > 2.86 else PP)
    return q_(respira=.4, raiz=(0, -.070*(1 - sube(t, .1, .5)) - .150*ba + .012*te + .05*al - .05*pl, -.04*ba), girar=(0, yaw, 0), aplasta=1 - .04*fz + .05*al - .05*pl, cadg=(16*ba, 0, 0), pecho=(30*ba - 12*al, 0, 2*te), cab=(-14*ba + 8*al*0, 0, 0), manos=dict(D=mv(t, FRENTE['D'], (.30, .85, GR_('D')), (1.66, 2.02, AR('D')), (2.95, 3.25, CORREA['D'])), I=mv(t, FRENTE['I'], (.30, .85, GR_('I')), (1.66, 2.02, AR('I')), (2.95, 3.25, CORREA['I']), (3.60, 3.95, CADERA_['I']))), puno=(.3 + .45*(t > 3.1), .3 + .45*(3.1 < t < 3.7)), pies=PP, rodillas=.35 + .7*ba, parp=(.16 + .7*fz + parpadea(t, 3.4),)*2, ceno=(14*fz,)*2, boca=16*fz + 14*fe, feliz=(.95*fe,)*2, cejas=((.004 + .02*fe, 16*fz - 6*fe),)*2, montana=1.0 if t > 3.08 else 0.0, monte=MO, nube=t/T_CAL,
              gramo=dict(brazos=((10, 120 + 30*te), (40, 90*fz)), aplasta=1 + .05*te, boca=1.0*(fz > .3), salta=.10*campana(t, 3.22, .13), ojos='cierra' if fz > .4 else 'abre'), fx=junta(hoyo_(t, .30, 3.9), sudor(t, 1.05, 1.62), puff(t, 1.70, (0, .05, -.60), 0, 12, 1.4, .8, .8, .3), trozos(t, 1.70, (0, .1, -.60), 10, fuerza=3.0), copos(t, 1.9, (0, 1.8, -.4), 8, 0, .7, 1.5, 1.4), puff(t, 3.14, (0, .02, .0), 0, 8, .9, .45)))


# ------------------------------------------------------------------------------ golpes, burla y victoria
T_GOL = .80
def p_golpe(t):
    """Le pegan en la panza: hunde, rebota y sigue. Gramo se agarra del moño."""
    h = K(t, (0, 0), (.05, 1, 'd'), (.22, -.35), (.40, .12), (.62, 0)); g = lim(h)
    return g_(raiz=(0, -.070 - .02*g, .010 - .055*h), girar=(-7*h, -12 + 6*h, 3*h), pecho=(9 + 10*h, 0, 0), cab=(-15 + 14*h, 8 - 10*h, -5*h), panza=-.10*h, manos=dict(D=dict(FRENTE['D'], p=su(FRENTE['D']['p'], (.10, -.04, -.10), h)), I=dict(FRENTE['I'], p=su(FRENTE['I']['p'], (-.10, -.04, -.10), h))), parp=(.10 + .8*g, .10 + .8*g), boca=22*g, cejas=((.02*g, 17 - 24*g),)*2, orejas=((16*h, 0),)*2, gramo=dict(brazos=((60*g + 10, 118*(1 - g)), (40 + 60*g, 0)), salta=.10*campana(t, .16, .14), giro=(0, 0, 14*h), ojos='cierra' if t < .34 else 'abre'), fx=junta(estrella(t, .0, V(.05, .72, .56), 0, 1.0, .22), puff(t, .02, (0, .72, .52), 0, 4, .5, .2, .4)))
T_FUE = 3.0
def p_golpe_fuerte(t):
    """Este sí lo sintió: trastabilla y cae sentado. Rebota en su propio trasero, tiembla el ring y Gramo vuela; vuelve a caer parado en su lugar."""
    tr = K(t, (0, 0), (.10, 1, 'd'), (.55, 1), (.80, 1)); st = K(t, (.32, 0), (.66, 1, 'a')); reb = campana(t, .84, .15); re2 = campana(t, 1.10, .10); le = K(t, (1.90, 0), (2.42, 1)); s_ = st*(1 - le); at = pulso(t, .10, .2, 1.3, 1.6); sac = pulso(t, 1.30, 1.45, 1.80, 1.95); sz = math.sin(TAU*4.5*t)*sac; z = -.30*K(t, (0, 0), (.42, .8, 'd'), (.66, 1))*(1 - le); w = lim((2.66 - t)*30) if t > .66 else 0.0
    q0 = V(0, 1.62, .04); gp = q0 + V(0, 0, z) + V(0, -.30*s_, -.10*s_); u = lim((t - .70)/.95); gp = gp + V(.06*math.sin(math.pi*u), 4*.95*u*(1 - u), 0); w = 1.0 if .70 < t < 1.65 else 0.0
    PS = dict(D=pie(x=.13, y=.03, z=.30, talon=-58, giro_=24), I=pie(x=-.13, y=.03, z=.28, talon=-54, giro_=-26)); PT = dict(D=pie(x=.09, y=.07*campana(t, .36, .12), z=-.10 + z*.5, giro_=20, talon=-20*st), I=pie(x=-.11, y=.07*campana(t, .16, .12), z=-.22, giro_=-24)); PP = PT if t < .5 else (pasa(PT, PS, sube(t, .5, .68)) if t < 1.9 else pasa(PS, P_G, sube(t, 1.95, 2.35)))
    return g_(raiz=(0, -.070 - .200*s_ + .13*reb + .05*re2, z), girar=(-14*tr*(1 - st) - 12*s_, -12*(1 - s_), 0), eje=(0, .42, 0), aplasta=1 - .10*campana(t, .68, .07) - .06*campana(t, .99, .06), pecho=(9 + 8*tr*(1 - le), 0, 3*sz), cab=(-15 + 16*at + 0*sac, 8*(1 - s_) + 24*sz, 0), panza=.06*reb - .05*campana(t, .70, .08), manos=dict(D=mv(t, FRENTE['D'], (.02, .30, mano((.62, .96, .22), codo=(1, 0, -.4))), (.62, .84, mano((.60, .34, -.02), codo=(1, 0, -.6), g=palma(1, (.4, -.3, .8), (0, -1, 0)))), (2.05, 2.45, FRENTE['D'])), I=mv(t, FRENTE['I'], (.02, .30, mano((-.62, 1.02, .16), codo=(1, 0, -.4))), (.62, .84, mano((-.60, .34, -.02), codo=(1, 0, -.6), g=palma(-1, (-.4, -.3, .8), (0, -1, 0)))), (2.05, 2.45, FRENTE['I']))), puno=(.2, .2), pies=PP, rodillas=1.0, parp=(.10 + .5*at + .5*sac,)*2, mareo=1.0 if .30 < t < 1.42 else 0.0, boca=26*tr*(t < .9) + 10*at*(t > .9), ceno=(16*(1 - at),)*2, cejas=((.030*at, 17 - 36*at),)*2, orejas=((20*tr*(t < 1), 0),)*2,
              gramo=dict(lugar=mu(gp), w=w, giro=(720*suave(u) if 0 < u < 1 else 0, 0, 0), brazos=((100, 0), (100, 0)) if t < 1.75 else ((10, 118), (40, 10)), ojos='cierra' if t < 1.7 else 'abre', boca=1.0*(t < 1.6), aplasta=1 - .25*campana(t, 1.70, .07)), fx=junta(estrella(t, .0, V(.05, 1.02, .50), 0, 1.7, .28), chispas(t, 0, V(.05, 1.0, .5), 8, 0, 2.0, .5), puff(t, .68, (0, .03, -.38), 0, 10, 1.2, .7, .7, .2), onda(t, .68, (0, 0, -.36), 1.1, .5, 1.0), grieta(t, .68, 2.3, (0, 0, -.40), .7), copos(t, 1.36, (0, 1.4, -.2), 6, 0, .5, .7, .5)))
T_MAR = 2.4
def p_mareado(t):
    """Aturdido: se bambolea como un trompo que se cansa, con espirales en los ojos. Gramo le hace viento con la paleta."""
    a = TAU*t/T_MAR; s, c = math.sin(a), math.cos(a)
    return g_(raiz=(.055*s, -.040, .035*c), girar=(6*c, -12 + 4*s, -7*s), pecho=(6 + 5*c, 0, -6*math.sin(a + .7)), cab=(-2 + 8*math.cos(a + 1.2), 8, -13*math.sin(a + 1.2)), manos=dict(D=mano((.56, .62 + .04*s, .22), codo=(1, -.3, -.6)), I=mano((-.56, .62 - .04*s, .22), codo=(1, -.3, -.6))), puno=(.3, .3), mareo=1.0, parp=(.06, .06), ceno=(0, 0), bajo=(0, 0), boca=11 + 3*s, lengua=.9, cejas=((.026, -14), (.012, -6)), orejas=((-14, 6), (-14, 6)), ritmo=dict(lengua=9.0, mareo=TAU*2/T_MAR), gramo=dict(brazos=((26 + 34*math.sin(a*5), 60), (50, 40)), giro=(0, 0, 8*s), boca=.7, cab=(20, 0, 0)), fx={f'FxEstrella{i}': dict(p=V(math.sin(a + TAU*i/3)*.36 + .055*s, 1.86 + .03*math.sin(2*a + i), math.cos(a + TAU*i/3)*.36), g=(0, math.degrees(a)*2, 0), s=.55) for i in range(3)})
T_BUR = 2.8
def p_burla(t):
    """Se da dos palmadas en la panza que suenan a tambor y te llama con la mano: «ven, ven». Gramo lo imita y se cae de tanto pegarse."""
    H = (.42, .74); go = [campana(t, h + .02, .09) for h in H]; ll = pulso(t, 1.05, 1.28, 2.20, 2.45); q = abs(math.sin(TAU*1.7*(t - 1.2)))*ll; pa = [K(t, (h - .20, 0), (h, 1, 'a'), (h + .05, 1), (h + .18, 0)) for h in H]
    PD = lambda a: palma_en(1, tuple(mz(V(.52, .92, .36), V(.20, .70, .49), a)), (-.7, .1, .4), (-.25, 0, -1), codo=(1.2, .1, -.2)); PI_ = lambda a: palma_en(-1, tuple(mz(V(-.52, .92, .36), V(-.20, .70, .49), a)), (.7, .1, .4), (.25, 0, -1), codo=(1.2, .1, -.2))
    return g_(raiz=(0, -.035, .010), girar=(-5*lim(sum(go)), -12, 0), cadg=(0, 0, 0), pecho=(-4, 0, 0), cab=(-6 - 6*ll, 8 - 6*ll, 9*ll), panza=-.09*sum(go) + .05*campana(t, .58, .08) + .05*campana(t, .90, .08), manos=dict(D=mv(t, FRENTE['D'], (.02, .20, PD(pa[0])), (.98, 1.26, palma_en(1, (.30, 1.00, .60), (0, .75, .7), (0, .8, -.6), codo=(1, -.7, 0))), (2.40, 2.72, FRENTE['D'])) if t > .22 else mv(t, FRENTE['D'], (.02, .20, PD(0))), I=mv(t, FRENTE['I'], (.04, .24, PI_(pa[1])), (1.0, 1.3, CADERA_['I']), (2.40, 2.74, FRENTE['I']))), puno=(.10 + .80*q, .10), pies=P_G, parp=(.10, .10 + .55*ll), feliz=(0, 0), boca=6*sum(go) + 9*ll, ceno=(10, 10), cejas=((.004 + .03*ll, 10), (.0, 14)), gramo=dict(brazos=((14 + 40*sum(go), 60*(1 - ll) + 100*ll*(.4 + .6*q)), (14 + 40*sum(go), 60*(1 - ll))), aplasta=1 - .12*sum(go), giro=(0, 0, 0)), fx=junta(*[estrella(t, h, V((-1)**i*.20, .72, .60), i, .55, .18) for i, h in enumerate(H)], *[copos(t, h, (0, .72, .55), 4, 5*i, .35, .6, .3) for i, h in enumerate(H)]))
T_CEL = 6.0
def p_celebra(t):
    """Ganó. Gramo levanta la paleta: ¡Tonelada! Él dice que no, que el campeón es otro: se saca a Gramo del moño con dos dedos, lo pone en la palma y lo
    levanta al cielo. Gramo saluda al público con los dos brazos. Reverencia de los dos."""
    ga = pulso(t, .10, .30, .95, 1.10); no = pulso(t, .95, 1.10, 1.50, 1.65)*math.sin(TAU*3*t); to = K(t, (1.45, 0), (1.85, 1)); al = K(t, (2.05, 0), (2.50, 1, 'r')); re = pulso(t, 4.10, 4.45, 4.85, 5.20); vu = K(t, (5.20, 0), (5.55, 1)); fe = pulso(t, 1.6, 1.8, 5.2, 5.5); ba = math.sin(TAU*1.6*(t - 2.5))*pulso(t, 2.5, 2.7, 3.9, 4.1); hu = abs(ba)
    PALMA = palma_en(1, (.30, 1.02, .50), (-.2, .1, 1), (0, 1, 0), codo=(1.1, -.5, -.2)); ALTO_ = palma_en(1, (.34, 1.62 + .02*ba, .22), (.1, .1, 1), (0, 1, 0), codo=(1, .0, .1)); PIN = palma_en(1, (.10, 1.56, .20), (-.5, .5, -.6), (-.5, -.6, -.6), 'cuerpo', codo=(1.2, .2, .3))
    GL = lugar('D', (-.028, 0, .010), palma(1, (0, 1, 0), (0, 0, 1)).T @ np.eye(3))
    def gl(): return [(1.0, dict(en='D', p=(-.030, 0, .0), g=rz(rad(90)) @ np.eye(3), s=1.0))]
    w = lim((t - 1.80)/.12) if t < 4 else 1 - lim((t - 5.30)/.28)
    return g_(respira=.6, raiz=(.03*ba, -.070 + .040*to*(1 - re) + .035*hu - .03*re, .01), girar=(0, -12 + 12*to*(1 - vu), 0), cadg=(9 - 9*to*(1 - re) + 6*re, 0, 0), pecho=(9 - 12*to*(1 - re) + 24*re, 6*al*(1 - re), -5*al*(1 - re)), cab=(-15 + 6*to - 12*al*(1 - re) + 22*re, 8 + 8*al*(1 - re) - 14*no, -8*al*(1 - re)), manos=dict(D=mv(t, FRENTE['D'], (.10, .35, CUELGA['D']), (1.05, 1.18, palma_en(1, (.24, 1.0, .62), (0, 1, .2), (0, 0, 1))), (1.46, 1.80, PIN), (1.86, 2.10, PALMA), (2.10, 2.50, ALTO_), (4.05, 4.40, PALMA), (5.15, 5.50, FRENTE['D'])), I=mv(t, FRENTE['I'], (.10, .35, CUELGA['I']), (1.9, 2.3, palma_en(-1, (-.10, 1.02, .52), (.7, .7, .2), (.2, 1, .2), codo=(1.1, -.4, .1))), (3.95, 4.40, mano((-.50, .52, .30), codo=(1, 0, -.6))), (5.15, 5.5, FRENTE['I']))), puno=(.12 + .5*pulso(t, 1.6, 1.75, 1.85, 1.95), .15), pies=dict(D=dict(P_G['D'], y=.05*max(0, ba)), I=dict(P_G['I'], y=.05*max(0, -ba))), rodillas=.7, ceno=(0, 0), bajo=(0, 0), parp=(.12 + .5*re, .12 + .5*re), feliz=(.95*fe*(1 - re),)*2, boca=9*ga + 20*fe*(1 - re), cejas=((.016*fe + .02*lim(abs(no)), -8),)*2, mira=(10*al, 12*al),
              gramo=dict(lugar=gl(), w=w, brazos=((20 + 10*ga, 165*ga), (28, 0)) if t < 1.4 else ((40 + 110*al*(1 - re) + 16*ba, 0), (40 + 110*al*(1 - re) - 16*ba, 0)), giro=(26*re, 0, 0), ojos='abre' if t < 1.9 else ('cierra' if t < 2.4 else 'risa'), boca=1.0*(ga > .4) + 1.0*(1.9 < t < 4), salta=.02*hu, pies=(20*pulso(t, 1.85, 1.9, 2.2, 2.4), -20*pulso(t, 1.85, 1.9, 2.2, 2.4))), fx=junta(brillos(t, .30, (.05, 1.95, .1), 3, 0, .2, .45, .06, .8), brillos(t, 2.45, (.34, 1.95, .30), 5, 0, .34, .6, .12, 1.2), brillos(t, 3.25, (.34, 1.95, .30), 5, 2, .34, .6, .12, 1.0), copos(t, 2.5, (0, 2.3, .1), 12, 0, .9, 2.4, 1.6)))


# ------------------------------------------------------------------------------ la muerte: el más fuerte era Gramo
T_MUE, T_TUM = 9.6, 1.72; YT = 68.0          # cae cruzado, para que desde adelante se lo vea entero y se vea quién lo levanta
CABEZA_ = V(-math.sin(rad(YT)), 0, -math.cos(rad(YT))); CERCA = V(-math.cos(rad(YT)), 0, math.sin(rad(YT)))          # hacia dónde queda la cabeza y qué costado queda a la vista
def tendido(y=0.0, ro=0.0, ca=1.0): return dict(girar=ry(rad(YT)) @ rx(rad(-90*ca)) @ ry(rad(ro)), eje=(0, .60, 0), raiz=tuple(V(0, -.265 + y, 0) - CABEZA_*.12))
PC_T = dict(D=pc(x=.05, y=.02, z=.10, talon=16, g=20), I=pc(x=-.05, y=.02, z=.07, talon=12, g=-24))
TEND_M = dict(D=mano((.60, .82, -.12), codo=(1, 0, -.6)), I=palma_en(-1, (-.16, .80, .43), (.7, -.5, .2), (.2, 0, -1), codo=(1.2, .1, -.1)))
def carga(l, f=0.0): return mano((sg[l]*(.47 + .04*f), (.80 if l == 'D' else 1.24) + .05*f, -.44 if l == 'D' else -.40), codo=(1, .1, -.2))          # brazos colgando mientras lo cargan
def pies_a(yaw, x=.09, z=0.0, paso=0.0):
    """Los dos pies parados con el cuerpo girado `yaw` grados; paso (0 a 1 y 0 a -1) levanta uno u otro."""
    c, s = math.cos(rad(yaw)), math.sin(rad(yaw)); return {l: pie(x=-e*.262 + e*(.262 + x)*c + z*s, z=-e*(.262 + x)*s + z*c, y=.07*max(0, e*paso), giro_=yaw + e*22, talon=10*max(0, e*paso)) for l, e in (('D', 1), ('I', -1))}
def p_muerte(t):
    """Gira como un trompo que se queda sin cuerda y cae de espaldas como un árbol. Gramo le cuenta: uno, dos... no puede seguir. Se seca los ojos, tira
    la paleta, se escupe las manos y se mete abajo. No se mueve. Otra vez. Y entonces el más chico de la montaña levanta al más grande."""
    ta = pulso(t, .05, .25, 1.05, 1.25); s = math.sin(TAU*1.05*t)*ta; ca = K(t, (1.12, 0), (T_TUM, 1, 'a')); bo = campana(t, T_TUM + .10, .12); L1, L2 = pulso(t, 5.02, 5.20, 5.52, 5.60), K(t, (6.15, 0), (6.35, .10), (6.55, .08), (7.35, 1, 's')); tr = temb(t, 13)*(pulso(t, 5.0, 5.1, 5.5, 5.6) + pulso(t, 6.15, 6.25, 7.35, 7.6) + .35*pulso(t, 7.4, 7.6, 20, 21)); son = pulso(t, 7.70, 7.95, 9.0, 9.4)
    yw = K(t, (0, -12), (.22, -20), (1.10, YT)); ro = -12*(1 - L2) + 1.2*tr*lim(L1 + L2) + 2.0*seno(t, 2.6)*L2
    if ca < 1: q = tendido(0, -12*ca, 1.0); cuerpo = dict(girar=ry(rad(yw)) @ rx(rad(-5*ta - 90*ca)) @ rz(rad(7*s*(1 - ca))) @ ry(rad(-12*ca)), eje=(0, .60*suave(ca*1.4), 0), raiz=tuple(V(.05*s, -.050*(1 - ca) + .30*math.sin(math.pi*ca)*ca, -.05*ta) + np.asarray(q['raiz'])*ca))
    else: cuerpo = tendido(.035*L1 + .245*L2 + .035*bo + .004*tr, ro)
    PP = pies_a(yw, .09, 0, math.sin(TAU*1.6*t)*ta) if ca < .22 else PC_T
    # Gramo: sale volando con la caída, corre a la cabeza, cuenta, llora y levanta
    q0 = V(0, 1.62, .04); q1 = CABEZA_*.70 + CERCA*.66; q2 = CABEZA_*1.16 + CERCA*.16; qa = CERCA*.50 + CABEZA_*.10; qb = CERCA*.36 + CABEZA_*.10; q3 = CERCA*.10 + CABEZA_*.12; YC = YT; YA = math.degrees(math.atan2(CERCA[0], CERCA[2]))
    corre = lambda a, b, u: mz(a, b, u) + V(0, .03*abs(math.sin(TAU*4*t)), 0)
    if t < 1.40: gp, w, gy = q0, 0.0, 0.0
    elif t < 2.10: gp, w, gy = salto_g(t, 1.40, 2.10, CABEZA_*.5 + V(0, 1.15, 0), q1, .60), 1.0, YA
    elif t < 2.45: gp, w, gy = q1, 1.0, YA + 40*sube(t, 2.15, 2.4)
    elif t < 2.95: gp, w, gy = corre(q1, q2, lim((t - 2.45)/.5)), 1.0, -100.0
    elif t < 4.62: gp, w, gy = q2, 1.0, YC*sube(t, 2.90, 3.0) - 100*(1 - sube(t, 2.90, 3.0))
    elif t < 5.0: u = lim((t - 4.62)/.38); gp, w, gy = corre(q2 + CERCA*.55*math.sin(math.pi*u)*.6, qa, u), 1.0, 95 - (95 - YA)*sube(t, 4.92, 5.0)
    elif t < 6.10: gp, w, gy = mz(qa, qb, sube(t, 5.0, 5.06)) + CERCA*.16*pulso(t, 5.56, 5.66, 5.95, 6.08), 1.0, YA
    else: gp, w, gy = mz(qb, q3, sube(t, 6.35, 7.15)), 1.0, YA
    H = (3.10, 3.42, 3.78); ho = max(pulso(t, h - .14, h - .02, h, h + .10) for h in H); llo = pulso(t, 3.95, 4.10, 4.40, 4.55); esc = pulso(t, 4.40, 4.46, 4.60, 4.66); em = lim(pulso(t, 5.02, 5.12, 5.5, 5.58) + sube(t, 6.12, 6.24)); ca_ = pulso(t, 5.54, 5.62, 5.92, 6.04); rod = pulso(t, 1.45, 1.6, 1.95, 2.05)
    GR = dict(lugar=mu(gp, (0, gy, 0)), w=w, giro=(-420*suave(lim((t - 1.40)/.70))*(t < 2.10) + 74*ca_ + 10*llo, 0, 3*tr*em), aplasta=1 - .30*campana(t, 2.14, .08) - .16*pulso(t, 6.15, 6.3, 6.9, 7.3) + .05*L2, brazos=((14 + 8*esc, 150*ho + 100*llo + 168*em + 60*esc) if t < 3.95 or llo + esc + em > .01 else (28, 0), (14, 100*llo + 168*em + 60*esc)) if t > 2.1 else ((110, 0), (110, 0)), cab=(18*llo + 8*(2.95 < t < 3.9), 0, 6*temb(t, 6)*llo), ojos='cierra' if (rod > .3 or llo > .3 or ca_ > .3 or (em > .4 and t < 7.45)) else 'abre', boca=1.0*(ho > .5) + .8*(t < 2.1 and t > 1.4) + 1.0*(em > .5), paleta=1 - lim((t - 4.02)*8), pies=((30*math.sin(TAU*4*t), -30*math.sin(TAU*4*t)) if 2.45 < t < 2.95 or 4.62 < t < 4.98 else (50*ca_ + 6*tr*em, 50*ca_ - 6*tr*em)))
    MU = lambda l: _mz(mv(t, FRENTE[l], (.05, .35, CUELGA[l]), (1.15, T_TUM, TEND_M[l])), carga(l, L2), lim(L2*1.4)); X_ = 1.0 if 2.0 < t < 7.62 else 0.0
    return g_(**cuerpo, respira=.2 + .6*ta, aplasta=1 - .10*campana(t, T_TUM + .02, .07), cadg=(9*(1 - lim(t*2)), 0, 0), pecho=(9*(1 - lim(t*2)) - 6*L2, 0, -5*s), cab=(-15*(1 - ta) - 4*ta + 8*s if ca < .2 else -4 - 24*L2 + 8*son, -16*(ca >= .2), -10*s if ca < .2 else 0), panza=.10*campana(t, T_TUM + .10, .09) - .05*campana(t, T_TUM + .01, .06), manos=dict(D=MU('D'), I=MU('I')), puno=(.3, .3), pies=PP, rodillas=.7, parp=(.10 + .55*ta*(t < 1.6) + .9*(t > 1.6) - .45*son,)*2, equis=X_, feliz=(0, 0) if t < 7.7 else (.95*son*(t > 8.15),)*2, mareo=0.0, ceno=(0, 0), bajo=(0, 0), boca=14*ta + 20*ca*(ca < 1) + 8*(1 <= ca)*(1 - son) + 9*son, lengua=.95 if 1.8 < t < 7.6 else 0.0, cejas=((.02, -14),)*2, orejas=((-10, 6),)*2, gramo=GR,
              fx=junta(sudor(t, .2, 1.2), puff(t, T_TUM, (0, .03, 0), 0, 12, 1.8, 1.1, .95, .3), onda(t, T_TUM, (0, 0, 0), 1.8, .6, 1.4), copos(t, T_TUM + .05, (0, .5, 0), 12, 0, 1.0, 1.6, .1, 1.0, .7), grieta(t, T_TUM, 4.8, (0, 0, 0), 1.2), *[puff(t, h, q2 - CABEZA_*.10, 3*i, 3, .30, .10, .35, .05) for i, h in enumerate(H)], lagrimas(t, 3.98, 4.50, .40), lagrimas(t, 8.3, 99, 1.3), brillos(t, 7.30, CERCA*.30 + V(0, .30, 0), 5, 0, .55, .8, .12, 1.1), brillos(t, 8.2, CERCA*.30 + V(0, .30, 0), 5, 0, .60, .8, .14, .9), puff(t, 6.2, qb, 0, 4, .35, .14), copos(t, 7.0, (0, 1.6, 0), 12, 0, 1.2, 2.5, 1.5)))
def lagrimas(t, a, b, T):
    """Las gotas que le saltan a Gramo cuando llora o hace fuerza."""
    if not a < t < b: return {}
    return lambda e: {f'FxSudor{i}': dict(p=e.pos['Gramo'] + CERCA*.05 + (-1)**i*CABEZA_*(.04 + .10*u) + V(0, .17 + .06*math.sin(math.pi*u) - .10*u*u, 0), g=(0, 0, 0), s=.55*math.sin(math.pi*u)) for i in range(2) for u in [((t - a)/T + .5*i) % 1.0]}
def _mz(A, B, w): return [(q[0]*(1 - w), q[1]) for q in _lista(A)] + [(q[0]*w, q[1]) for q in _lista(B)]
T_DRR = 2.6
def p_derrotado(t):
    """Queda arriba de Gramo, que tiembla entero pero no lo suelta."""
    tr = math.sin(TAU*round(13*T_DRR)*t/T_DRR)*.35; s = seno(t, 2.6)
    P = p_muerte(9.6); P.update(tendido(.245 + .004*tr, 1.2*tr + 2.0*seno(t, 2.6, 9.6/2.6)), respira=.3 + .3*resp(t, 2.6), nube=0.0); g = dict(P['gramo']); g.update(giro=(0, 0, 3*tr), aplasta=1.05 + .02*s, pies=(6*tr, -6*tr)); P['gramo'] = g; P['fx'] = junta(lagrimas(t, -1.3, 9, 1.3)); return P


CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Pesas', T_PES, desde(p_pesas, p_idle, .15, .35, T_PES)), ('Te', T_TE, desde(p_te, p_idle, .10, .30, T_TE)), ('Ritual', T_RIT, desde(p_ritual, p_idle, .10, .30, T_RIT)), ('Trampolin', T_TRA, desde(p_trampolin, p_idle, .10, .35, T_TRA)), ('Duerme_loop', T_DOR, p_duerme),
         ('Caminar_loop', T_CAM, p_caminar), ('Acecha_loop', T_ACE, p_acecha), ('Correr_loop', T_CRR, p_correr), ('Retrocede_loop', T_RTR, p_retrocede), ('Te_vio', T_VIO, desde(p_te_vio, p_idle, .08, .25, T_VIO, p_guardia)), ('Guardia_loop', T_GUA, p_guardia), ('Se_calma', T_CAL, desde(p_se_calma, p_guardia, .06, .25, T_CAL, p_idle)), ('Burla', T_BUR, desde(p_burla, p_guardia, .05, .20, T_BUR)),
         ('Golpe', T_GOL, desde(p_golpe, p_guardia, 0, .20, T_GOL)), ('Golpe_fuerte', T_FUE, desde(p_golpe_fuerte, p_guardia, 0, .30, T_FUE)), ('Mareado_loop', T_MAR, p_mareado), ('Celebra', T_CEL, desde(p_celebra, p_guardia, .10, .30, T_CEL)), ('Muerte', T_MUE, desde(p_muerte, p_guardia, .05)), ('Derrotado_loop', T_DRR, p_derrotado)]

def _uno(k):
    """Hornea un clip en un proceso aparte y devuelve sus cuadros."""
    m, lista = _uno.datos; n, T, f = lista[k]; a = Tonelada(m); r = Resortes(a); g = []
    class Copia:
        def clip(s, nombre, dur, pose, fps=30): g.append((nombre, dur, [pose(min(dur, i/fps)) for i in range(int(round(dur*fps)) + 1)], fps))
    hornear(Copia(), r, n, T, f)
    if _uno.mide:          # a qué manos no les alcanzó el brazo
        mal = {}
        for i in range(int(T*10)):
            r.paso(f(i/10), i/10, 1/120)
            for l in 'DI':
                if a.falta[l] > .05: mal.setdefault(l, []).append((i/10, round(a.falta[l], 2)))
        if mal: print(n, {l: (len(v), max(v, key=lambda q: q[1])) for l, v in mal.items()}, flush=True)
    return g[0]
_uno.mide = False
def animar(m, solo=None, lista=None, procesos=4):
    """Hornea los clips, varios a la vez (los más largos primero)."""
    import multiprocessing as mp
    L = [c for c in (lista or CLIPS) if solo is None or c[0] in solo]; _uno.datos = (m, L); orden = sorted(range(len(L)), key=lambda k: -L[k][1]*(2.5 if L[k][0].endswith('_loop') else 1.2))
    if procesos > 1 and len(L) > 1:
        with mp.get_context('fork').Pool(min(procesos, len(L))) as p: hechos = dict(zip(orden, p.map(_uno, orden, chunksize=1)))
    else: hechos = {k: _uno(k) for k in orden}
    for k in range(len(L)): n, T, Q, fps = hechos[k]; m.clip(n, T, lambda t, Q=Q, fps=fps: Q[min(len(Q) - 1, int(round(t*fps)))], fps)
