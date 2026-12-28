"""Lo que hace la Escorpiona sobreprotectora cuando no está atacando: sus gracias, sus marchas, los golpes que recibe y la muerte (motor: escorpiona_actor.py).

Todo sale del adjetivo. Para Doña Ponzoña cualquier cosa es un peligro para sus hijos, empezando por su propio aguijón: por eso anda con un corcho en
la punta. Cuando se lo saca, ¡pop!, es que va en serio (Te_vio). El chiste que se repite: los cuenta y siempre le falta Siete, que está sentado en su
moño. En la rabieta es lo mismo, a gritos. Y se cierra en la muerte: esta vez son los siete los que la cuidan a ella.
"""
import math
import numpy as np
import actor
from prismas import *
from escorpiona_actor import *
from actor import polvo, estrella, _lista, vuela, cae, cadena
from escorpiona import SITIO, MIRA
X, Y, Z = X_, Y_, Z_

# ------------------------------------------------------------------------------ ayudas
def mu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('mundo', tuple(float(x) for x in p), g, s)
def en(e, p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar(e, tuple(float(x) for x in p), g, s)
def mv(t, A, *pasos): return cadena(t, A, *[(a, b, dict(B) if isinstance(B, dict) else B) for a, b, B in pasos])
def manos_(t, A, *pasos): return {l: mv(t, A[l], *[(a, b, B[l]) for a, b, B in pasos]) for l in 'DI'}
def resp(t, T=2.8, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .10) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def K(t, *k): return float(ks(t, *k))
def KV(t, *k): return tuple(float(x) for x in ks(t, *k))
def rc(t, *k):
    """La cola entre varias posturas: (segundo, rabo(...)[, forma]). Todas en el mismo espacio; si cambia, se mezcla por peso."""
    if len({q[1]['en'] for q in k}) == 1: f = lambda c: ks(t, *[(q[0], np.asarray(q[1][c], float)) + tuple(q[2:]) for q in k]); return rabo(tuple(f('g')), tuple(f('d')), tuple(f('w')), k[0][1]['en'], float(f('q')), float(f('s')))
    if t <= k[0][0]: return k[0][1]
    for a, b in zip(k, k[1:]):
        if t < b[0]: u = float(lim(actor.FORMA[b[2] if len(b) > 2 else 's']((t - a[0])/(b[0] - a[0])))); return [(1 - u, a[1]), (u, dict(b[1]))]
    return k[-1][1]
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f
def en_pza(e, n, p): return e.pos[n] + e.W[n] @ (np.asarray(p, float) - e.P[n])
def en_cab(e, p): return en_pza(e, 'Cabeza', p)
def punta_(e, d=(0, 0, 0)): return e._en('punta')[1](d)
def garra_(e, l, d=(0, 0, 0)): return e._en(l)[1](d)
def recuerda(e, clave, t, t0, fn):
    """Mide algo una sola vez, en el momento t0, y lo sigue contestando después."""
    M = e.__dict__.setdefault('mem', {})
    if t < t0: M.pop(clave, None); return fn()
    if clave not in M: M[clave] = fn()
    return M[clave]
def lleva_a(d): return lleva(Z, uni(np.asarray(d, float)))
def su(a, b, w=1.0): return tuple(x + y*w for x, y in zip(a, b))
def rit(T): return dict(mareo=TAU*max(1, round(7.5*T/TAU))/T, quel=TAU*max(1, round(14*T/TAU))/T)

# ------------------------------------------------------------------------------ las crías
def ninos(t, T=4.0, animo='calma', mira=(0, 0), w=1.0, **k):
    """Qué hacen los siete a la vez. animo: calma, miran, susto, fiesta, reto (puños arriba). k: c0=dict(...) cambia a uno."""
    o = {}
    for i in range(7):
        c = max(1, round(T/(1.9 + .23*i))); f = i*.37; s1, s2 = seno(t*c, T, f), seno(t*max(1, round(T/(1.3 + .17*i))), T, f*2.1); q = dict(cab=(4*s2, 16*s1, 5*s2), cola=(10*s1, 14*s2), aplasta=1 + .025*s2, pin=((8*s1, 10*s2), (8*s2, 10*s1)))
        if animo == 'miran': q.update(cab=(mira[1] + 3*s2, mira[0] - MIRA[i] + 5*s1, 3*s1))
        elif animo == 'susto': q.update(hunde=(.62 + .05*s1)*w if i < 6 else .10*w, ojos='cierra', cab=(18, 0, 6*s1), pin=((-30, 70), (-30, 70)), giro=(0, 0, 1.5*math.sin(TAU*round(9*T)/T*t + i)))
        elif animo == 'fiesta': h = abs(math.sin(math.pi*(t*max(1, round(T*(2.1 + .13*i)))/T + f))); q.update(salta=.055*h, ojos='risa', boca=.8, cab=(-10, 10*s1, 8*s2), pin=((24, 95 + 20*s2), (24, 95 - 20*s2)), aplasta=.93 + .12*h)
        elif animo == 'reto': q.update(cab=(-6 + 4*s2, mira[0] - MIRA[i] + 5*s1, 0), boca=.5 + .4*max(0, s2), pin=((10, 60 + 40*max(0, s1)), (10, 60 + 40*max(0, -s1))), salta=.012*abs(s2))
        if i == 4: q = dict(ojos='cierra', cab=(20 + 2*s1, 0, 14), pin=((0, 0), (0, 0)), cola=(24, 0), aplasta=1 + .045*seno(t*max(1, round(T/2.4)), T), hunde=.10)          # Cinco duerme pase lo que pase
        if i == 6 and animo in ('calma', 'miran'): q.update(pin=((14, 26 + 8*s1), (14, 26 + 8*s2)), capa=-14 - 10*s2)
        elif i == 6: q.update(capa=-26 - 14*s2)
        q.update(k.get(f'c{i}', {})); o[i] = q
    return o

# ------------------------------------------------------------------------------ posturas
MI = par((.150, .690, .485), (-.72, .02, .69), (.10, 1, .10), codo=(1.1, -.55, -.45))          # las pinzas cruzadas adelante, de señora
MG = dict(D=garra((.560, 1.110, .400), (-.10, .72, .68), (.35, .62, -.70), codo=(1.2, -.45, -.40)), I=garra((-.540, .980, .500), (.16, .52, .84), (-.35, .80, -.50), codo=(1.2, -.45, -.40)))
MJ = par((.330, .600, .330), (-.90, -.10, .15), (.2, .8, .6), codo=(1.4, .1, -.7))          # en jarras
TAPA = par((.130, 1.030, .400), (-.30, .85, -.10), (.1, .2, 1), codo=(1, -.7, .1))
ABRE = par((.640, .960, .300), (.60, .50, .62), (-.2, .8, -.4), codo=(1, -.2, -.6))
C_I = rabo((0, 1.755, -.365)); C_G = rabo((.230, 1.690, -.060), (-.12, -.40, 1), (.1, .35, -1))
QUI = con(manos=MI, pinza=(.12, .18), parp=(.10, .10), cejas=((.004, -5), (.004, -5)), cola=C_I, quel=.25)
PG = {n: paso(*(np.array(REST[n][:2])*1.07), REST[n][2]) for n in NP}
QG = con(manos=MG, pinza=(.85, .70), pies=PG, cad=(0, -.055, .0), cadg=(2, 0, 0), pecho=(9, 0, 0), cab=(-9, 0, 0), parp=(.14, .14), ceno=(13, 13), cejas=((-.004, 17), (-.004, 17)), bajo=(.2, .2), boca=('M', 1.0), cola=C_G, corcho=0.0, colaf=.45, quel=.8, rodillas=.15)
def q_(b=None, **k): return con(QUI if b is None else b, **k)
def g_(**k): return con(QG, **k)

# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 1.80, .10), dura=.8, tam=1.0):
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
        if 0 <= u <= 1: a = 2.4*i + .7; out[f'FxBrillo{(n0 + i) % 6}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*R, math.cos(a)*R*.8, .08), g=(0, -20, 90*u), s=max(.002, tam*(1 - .22*(i % 3))*math.sin(math.pi*u)**.7))
    return out
def ting(t, t0, donde, tam=1.0, i=0, dura=.45):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return lambda e: {f'FxBrillo{i}': dict(p=donde(e) if callable(donde) else V(*donde), g=(0, -20, 90*u), s=max(.002, tam*math.sin(math.pi*u)**.7))}
def corazones(t, t0, donde, n=4, cada=.14, dura=1.1, sube_=.40, tam=1.0, R=.16):
    def f(e):
        o = {}
        for i in range(n):
            u = (t - t0 - i*cada)/dura
            if 0 <= u <= 1: o[f'FxCorazon{i % 5}'] = dict(p=(donde(e) if callable(donde) else V(*donde)) + V(R*math.sin(2.4*i + u*4), sube_*u, .06*math.cos(2.4*i)), g=(0, 0, 16*math.sin(u*9 + i)), s=max(.002, tam*(.7 + .3*(i % 2))*lim(u*7)*lim((1 - u)*3)))
        return o
    return f
def onda(t, t0, c, R=1.0, dura=.55, alto=1.0, k=0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.20 + .80*(1 - (1 - u)**2.2)); return {f'FxOnda{k}': dict(p=V(*c), g=(0, 30*u, 0), s=np.array([r, max(.05, alto*(1 - u*u)), r]))}
def marca(t, t0, t1, c, s=1.0, k=0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {f'FxMarca{k}': dict(p=V(*c), g=(0, 14*math.sin(t*3), 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def franja(t, t0, t1, p, yaw=0.0, s=1.0, k=0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {f'FxMarcaL{k}': dict(p=V(*p), g=(0, yaw, 0), s=max(.002, s*u*(1 + .03*math.sin(t*20))))} if u > 0 else {}
def chispas(t, t0, c, n=8, n0=0, fuerza=2.0, dura=.6, tam=1.0, sub=.9):
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(n): a = TAU*i/n + .4*(i % 2); r = fuerza*dura*(1 - (1 - u)**2.2)*(.7 + .3*(i % 3))*.6; out[f'FxChispa{(n0 + i) % 12}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*r, sub*(.3 + .4*(i % 3))*(1 - (1 - u)**2) - .5*u*u, math.cos(a)*r), g=(0, 160*u, 40*i), s=tam*math.sin(math.pi*min(1, u + .12))**.6)
    return out
def saltan(pieza, total, t, t0, c, n=10, n0=0, fuerza=2.4, dura=.9, abre=1.0, tam=1.0, semi=0, g=8.0, dire=(0, 0, 0)):
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .3*math.sin(i*5.1); f = fuerza*(.70 + .6*((i*37 + semi*13) % 10)/10); v = V(math.sin(a)*abre*(.6 + .6*(i % 2)), f, math.cos(a)*abre*(.6 + .6*(i % 2))) + V(*dire); p = np.asarray(c, float) + v*u - V(0, .5*g*u*u, 0)
        if p[1] < .03: p[1] = .03
        out[f'{pieza}{(n0 + i) % total}'] = dict(p=p, g=(300*u + 60*i, 200*u, 90*i) if pieza != 'FxGota' else (0, 0, 0), s=tam*(.8 + .3*(i % 3))*lim((dura - u)*6)*lim(u*30 + .3))
    return out
def trozos(t, t0, c, n=12, n0=0, **k): return saltan('FxTrozo', 12, t, t0, c, n, n0, **k)
def gotas(t, t0, c, n=6, n0=0, **k): return saltan('FxGota', 12, t, t0, c, n, n0, **{**dict(tam=.55, fuerza=1.9, abre=.8, dura=.6), **k})
def charco(t, t0, t1, c, s=1.0, k=0): return {f'FxCharco{k}': dict(p=V(*c) + V(0, .002*k, 0), g=(0, 40*k, 0), s=s*K(t - t0, (0, .15), (.10, 1.12, 'd'), (.20, 1.0))*lim((t1 - t)*3))} if t0 < t < t1 else {}
def puff(t, t0, c, n0=0, n=6, tam=1.0, abre=.35, dura=.6, alto=.14, semi=0): return polvo(t, t0, np.asarray(c, float), n0, n, abre, tam, dura, alto, semi)
def vapor(t, t0, c, n=4, n0=0, tam=.8, dura=1.0, sube_=.45, cada=.10, abre=.12):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: out[f'FxVapor{(n0 + i) % 8}'] = dict(p=np.asarray(c, float) + V(abre*math.sin(i*2.4 + 3*u), sube_*u, abre*.5*math.cos(i*2.4)), g=(0, 60*u + 40*i, 30*u), s=max(.002, tam*(.4 + .8*u)*lim(u*8)*lim((1 - u)*3)))
    return out
def grieta(t, t0, t1, c, s=1.0): return {'FxGrieta': dict(p=V(*c) + V(0, .004, 0), s=s*lim((t - t0)*14 + .05)*lim((t1 - t)*3))} if t0 < t < t1 else {}
def sudor(t, a, b, n=2, c=(-.24, 1.24, .20)):
    def f(e):
        o = {}
        if a < t < b:
            for i in range(n): u = ((t - a)/.45 + i/n) % 1.0; g = (-1)**i; o[f'FxSudor{i}'] = dict(p=en_cab(e, (g*(abs(c[0]) + .16*u), c[1] - .30*u*u + .09*math.sin(math.pi*u), c[2])), g=(0, 0, -g*40), s=1.2*math.sin(math.pi*u))
        return o
    return f
def patitas(t, B, h=.16, n0=0, n=4, tam=.45, desde=0.0, hasta=1e9):
    """Polvito en cada pisada de una carrera."""
    o = {}
    if desde <= t <= hasta: k = int((t - desde)/h); u = (t - desde)/h - k; b = B(t); [o.update(puff(t, desde + k*h, (b[0] + (-1)**(k + j)*.40, 0, b[1] - .35 + .5*j), n0 + 2*j, 2, tam, .14, h*1.0, .08, semi=k)) for j in range(max(1, n//2))]
    return o


# ------------------------------------------------------------------------------ reposos
def Idle(t, T=4.0):
    a = resp(t, T/2); s1 = seno(t, T); s2 = seno(t, T, .25); mx = K(t, (0, 0), (.5, -20), (1.2, -20), (1.7, 22), (2.6, 22), (3.2, 0), (4, 0)); my = K(t, (0, 0), (.5, -4), (1.2, -4), (1.7, 2), (2.6, -10), (3.2, 0), (4, 0))
    cl = campana(t, 2.25, .16) + campana(t, 2.55, .16)
    return q_(respira=a, cad=(.010*s1, -.012 + .012*a, 0), cadg=(0, 0, 1.2*s1), pecho=(1.5*a, .10*mx, -1.2*s1), cab=(-my*.4 + 1.5*a, .55*mx, 3*s2), mira=(mx*.6, my*.5), parp=(.10 + .9*parpadea(t, .95, 3.05),)*2, manos=dict(D=garra((.150, .690 + .010*a, .485), (-.72, .02, .69), (.10, 1, .10), codo=(1.1, -.55, -.45)), I=garra((-.150, .690 + .010*a, .485), (.72, .02 + .1*cl, .69), (-.10, 1, .10), codo=(1.1, -.55, -.45))), pinza=(.12 + .30*cl, .18 + .35*campana(t, 1.0, .2)),
              cola=rabo((.050*s2, 1.755 + .018*a, -.365 + .02*s1), (.06*s2, -.42, 1)), movil=t/T, cuna=(1.0*s2, 3.2*s1), nuca=dict(mira=(-24*seno(t, T, .1), 6*s1), parp=.08 + .9*parpadea(t, 1.9)), orejas=((3*s1, 2*s2), (3*s2, 2*s1)), crias=ninos(t, T), ritmo=rit(T))
def Guardia(t, T=1.6):
    a = resp(t, T); s1 = seno(t, T); s2 = seno(t, T, .25); s4 = seno(2*t, T)
    return g_(respira=a, cad=(.022*s1, -.055 - .014*a, 0), cadg=(2, 0, 1.5*s1), pecho=(9 + 1.5*a, 3*s1, -2*s1), cab=(-9 - 1.5*a, -3*s1, 1.5*s2), manos=dict(D=garra((.560 + .015*s1, 1.110 + .030*s2, .400 + .020*s1), (-.10, .72, .68), (.35, .62, -.70), codo=(1.2, -.45, -.40)), I=garra((-.540 + .015*s1, .980 - .030*s2, .500 - .020*s1), (.16, .52, .84), (-.35, .80, -.50), codo=(1.2, -.45, -.40))),
              pinza=(.80 - .75*campana(t, .40, .13), .68 - .62*campana(t, 1.15, .13)), cola=rabo((.230 + .060*s1, 1.690 + .025*s2, -.060 + .035*s4), (-.12 + .08*s1, -.40, 1), (.1, .35, -1)), movil=2*t/T, cuna=(0, 3*s1), nuca=dict(mira=(20*s1, 0), parp=.25), crias=ninos(t, T, 'reto'), ritmo=rit(T))
REPO = dict(Idle=(Idle, 4.0), Guardia=(Guardia, 1.6))

# ------------------------------------------------------------------------------ una acción sale de un reposo y vuelve a otro
def _funde(a, b, w):
    """Mezcla dos posturas completas: w = 0 es a, w = 1 es b."""
    if w <= 0: return a
    if w >= 1: return b
    o = dict(a)
    for k in BASE:
        x, y = a[k], b[k]
        if k in ('manos',): o[k] = {l: [(q*(1 - w), h) for q, h in _lista(x[l])] + [(q*w, h) for q, h in _lista(y[l])] for l in 'DI'}
        elif k == 'cola': o[k] = [(q*(1 - w), h) for q, h in _lista(x)] + [(q*w, h) for q, h in _lista(y)]
        elif k == 'pies': o[k] = {n: _mezp(x.get(n) or paso(*REST[n]), y.get(n) or paso(*REST[n]), w) for n in NP}
        elif k == 'crias': o[k] = {i: _mezc(x.get(i, {}), y.get(i, {}), w) for i in range(7)}
        elif k == 'nuca': o[k] = dict(mira=tuple(p*(1 - w) + q*w for p, q in zip(x.get('mira', (0, 0)), y.get('mira', (0, 0)))), parp=x.get('parp', .1)*(1 - w) + y.get('parp', .1)*w)
        elif k == 'boca': o[k] = x if w < .5 else y
        elif k in ('corcho', 'luz', 'descalza'): o[k] = x if w < .5 else y
        elif k in ('fx', 'final', 'ritmo'): o[k] = x if w < .5 else y
        elif k == 'movil': o[k] = x + ((y - x + .5) % 1.0 - .5)*w
        elif isinstance(x, (int, float)): o[k] = x*(1 - w) + y*w
        else: o[k] = tuple(map(tuple, np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)) if np.ndim(x) > 1 else tuple(np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)
    return o
def _mezp(a, b, w):
    if a['en'] != b['en']: return a if w < .5 else b
    return {k: (a[k]*(1 - w) + b[k]*w if k != 'en' else a[k]) for k in a}
def _mezc(a, b, w):
    o = {}
    for k in CRI0:
        x, y = a.get(k, CRI0[k]), b.get(k, CRI0[k])
        if k in ('ojos',): o[k] = x if w < .5 else y
        elif k == 'corre': o[k] = x if w < .9 else y
        elif k == 'lugar': o[k] = x if y is None else (y if x is None else [(q*(1 - w), l) for q, l in _lista(x)] + [(q*w, l) for q, l in _lista(y)])
        elif k == 'w': o[k] = (x if a.get('lugar') is not None else 0.0)*(1 - w) + (y if b.get('lugar') is not None else 0.0)*w
        elif isinstance(x, (int, float)): o[k] = x*(1 - w) + y*w
        else: o[k] = tuple(map(tuple, np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)) if np.ndim(x) > 1 else tuple(np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)
    return o
def accion(f, sale='Guardia', llega='Guardia', T=1.0, a=.16, b=.24):
    """Envuelve una acción: arranca en el reposo del que sale y termina en el reposo al que llega (que llega andando a su segundo 0)."""
    F0, T0 = REPO[sale]; F1, T1 = REPO[llega] if llega else (None, 1)
    def g(t):
        p = f(t)
        if t < a: p = _funde(F0(t % T0), p, suave(t/a))
        if F1 and t > T - b: p = _funde(p, F1((t - T) % T1), suave((t - T + b)/b))
        return p
    g.previo = REPO[sale]; g.vuelve = REPO[llega] if llega else None; g.T = T; return g

CLIPS = {}
def clip(nombre, T, sale=None, llega='mismo', a=.16, b=.24):
    """Anota una animación. sale=None: bucle."""
    def d(f): CLIPS[nombre] = (f, T, None) if sale is None else (accion(f, sale, sale if llega == 'mismo' else llega, T, a, b), T, sale); return f
    return d
CLIPS['Idle_loop'] = (Idle, 4.0, None); CLIPS['Guardia_loop'] = (Guardia, 1.6, None)


# ------------------------------------------------------------------------------ cómo se mueve el cuerpo y cómo se mueven los niños
def anda(t, B, h=.16, y=0.0, abre=1.0, giro_=(0, 0), **k):
    """El cuerpo recorre B(t) = (x, z, rumbo) y las ocho pantuflas pisan solas."""
    b = B(t); return dict(raiz=(b[0], y, b[1]), girar=(giro_[0], b[2], giro_[1]), pies=patea(t, B, h, abre=abre, **k))
def marcha(t, v, h, abre=1.0, **k): return cinta(patea(t + 64*h, lambda u: (0, v*u, 0), h, abre=abre, **k), (0, v*(t + 64*h)))
def baja(t, i, t0, t1, p, yaw=0.0, alto=.35, **k):
    """La cría i salta de su sitio a un lugar del mundo."""
    u = lim((t - t0)/(t1 - t0)); return dict(k, lugar=mu(p, (0, yaw, 0)), w=suave(u), salta=alto*4*u*(1 - u), pin=((30, 60*math.sin(math.pi*u)), (30, 60*math.sin(math.pi*u))) if 0 < u < 1 else k.get('pin', ((0, 0), (0, 0))))
def camina(t, t0, t1, a, b, paso_=.16):
    """Camina por el mundo de a hasta b: (punto, rumbo, fase de las patitas o None)."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = lim((t - t0)/(t1 - t0)); d = b - a; L = float(np.linalg.norm(d)); return a + d*u, math.degrees(math.atan2(d[0], d[2])), (u*L/paso_ if 0 < u < 1 else None)
def sube_a(t, t0, t1, de, a, alto=.35, **k):
    """De un lugar a otro por el aire."""
    u = lim((t - t0)/(t1 - t0)); return dict(k, lugar=[(1 - suave(u), de), (suave(u), a)], salta=alto*4*u*(1 - u))


# ------------------------------------------------------------------------------ gracias
@clip('Cuenta', 5.4, 'Idle')
def Cuenta(t):
    """Los cuenta: uno, dos... seis. ¿¡Y Siete!? Está en su moño, contando con ella."""
    TC = [.55, .86, 1.17, 1.48, 1.79, 2.10]; n = sum(t > a for a in TC); toca = max(campana(t, a, .14) for a in TC); pan = pulso(t, 2.35, 2.55, 3.75, 3.95); cari = sube(t, 3.95, 4.25)
    tw = K(t, (0, 0), (.45, -46), (2.2, -46), (2.45, 0), (2.7, 34, 'd'), (2.95, 34), (3.2, -34, 'd'), (3.5, -34), (3.75, 0), (5.4, 0)); yaw_c = K(t, (0, 0), (.45, -62), (2.2, -66), (2.45, 0), (2.7, 56, 'd'), (2.95, 52), (3.2, -56, 'd'), (3.5, -52), (3.78, 0))
    dedo = garra((-.42, .98 + .05*toca, -.05), (.10 + .5*math.sin(n*1.7)*.4, -.30 - .25*toca, -.90), (0, 1, -.4), 'cuerpo', codo=(1.3, .2, -.2)); moño = garra((.10, 1.46, .16), (-.45, .15, -.60), (0, 1, .4), 'cabeza', codo=(1.3, .3, .1)); mej = garra((.250, .985, .355), (-.45, .72, -.25), (.2, .2, 1), 'pecho', codo=(1.1, -.6, .1))
    I = mv(t, MI['I'], (.25, .50, dedo), (2.15, 2.45, espejo(mej)), (3.75, 4.05, MI['I'])); D = mv(t, MI['D'], (2.15, 2.45, mej), (3.70, 4.00, moño), (4.75, 5.10, MI['D']))
    ni = ninos(t, 5.4, 'miran', (-40, 0)); [ni[i].update(salta=.05*campana(t, TC[i], .16), ojos='risa' if campana(t, TC[i], .22) > .05 and i != 4 else ni[i].get('ojos', 'abre'), pin=((20, 90*campana(t, TC[i], .2)), (0, 0))) for i in range(6)]; ni[6].update(cab=(10, -20*(t < 2.2) + 25*math.sin(t*5)*pan, 0), pin=((10, 40 + 50*toca), (10, 30)), ojos='risa' if t > 3.95 else 'abre', aplasta=1 - .18*campana(t, 4.05, .16) - .10*campana(t, 4.38, .14) - .10*campana(t, 4.66, .14), boca=.8*(t > 3.9)*(.5 + .5*math.sin(t*22)))
    return q_(cad=(0, -.02*pan*abs(math.sin(t*14)), 0), pecho=(3 + 5*toca*(t < 2.2) - 4*pan, tw, 0), cab=(4*(t < 2.2) + K(t, (3.75, 0), (4.0, -16), (4.9, -12), (5.2, 0)), yaw_c - tw*.4, 4*cari*math.sin(t*4)), mira=KV(t, (0, (0, 0)), (.4, (-24, -8)), (2.2, (-24, -8)), (2.4, (0, 0)), (2.7, (26, 0), 'd'), (3.2, (-26, 0), 'd'), (3.7, (0, 0)), (3.95, (4, 24)), (4.9, (4, 20)), (5.2, (0, 0))),
              abre=1 + .16*pan, pup=1 - .42*pan, parp=(.10 + .9*parpadea(t, 1.0, 4.95)*(1 - pan),)*2, cejas=((.030*pan, -22*pan - 6), (.030*pan, -22*pan - 6)), feliz=(cari*pulso(t, 4.0, 4.2, 4.8, 5.0),)*2, boca=('A', .9 + .2*math.sin(t*24)) if pan > .4 else (('A', .35 + .5*toca) if toca > .15 else ('S', 1)), manos=dict(D=D, I=I), pinza=(K(t, (2.2, .15), (2.4, .7), (3.7, .7), (4.0, .1)), .15 + .5*(t < 2.2)*(1 - toca) + .6*pan), quel=.3 + pan,
              cola=rc(t, (0, C_I), (2.3, C_I), (2.5, rabo((0, 1.86, -.42), (0, .25, 1)), 'r'), (3.7, rabo((0, 1.86, -.42), (0, .25, 1))), (4.1, C_I)), colaf=.35 + .3*pan, nuca=dict(mira=(20*math.sin(t*11)*pan, 0), parp=.05), crias=ni, movil=t/5.4, fx=junta(aviso(t, 2.38, (0, 1.95, .1)), sudor(t, 2.5, 3.8), corazones(t, 4.15, lambda e: en_pza(e, 'Mono', SITIO[6]) + V(0, .16, 0), 4)))

@clip('Teje', 5.0, 'Idle')
def Teje(t):
    """Le teje un chaleco a Siete, se lo pone... y Siete se lo saca y lo tira."""
    tj = pulso(t, .25, .45, 2.0, 2.2); f = math.sin(TAU*5*t); pon = sube(t, 2.15, 2.6); siet = sube(t, 2.6, 2.7); tira = 3.55
    a = garra((.150 + .02*f*tj, .850 + .02*abs(f)*tj, .600), (-.80, .20, .45), (.1, 1, 0), codo=(1.1, -.5, -.4)); b = garra((-.150 + .02*f*tj, .790 + .02*abs(math.cos(TAU*5*t))*tj, .560), (.80, .20, .45), (-.1, 1, 0), codo=(1.1, -.5, -.4)); m1 = par((.095, 1.50, .160), (-.55, .10, -.45), (0, 1, .4), 'cabeza', codo=(1.3, .3, .1))
    M = {l: mv(t, MI[l], (.10, .35, dict(D=a, I=b)[l]), (2.15, 2.60, m1[l]), (2.95, 3.35, MI[l])) for l in 'DI'}; ni = ninos(t, 5, 'calma'); ena = pulso(t, 3.1, 3.2, 3.9, 4.1); ni[6].update(aplasta=1 - .10*campana(t, 2.65, .15), giro=(0, 0, 10*math.sin(t*40)*pulso(t, 2.6, 2.7, 3.35, tira)), cab=(0, 0, 14*math.sin(t*34)*pulso(t, 2.75, 2.85, 3.35, tira)), pin=((20, 100*campana(t, tira, .2) + 20), (20, 100*campana(t, tira, .2) + 20)), boca=.7*pulso(t, 2.7, 2.8, 3.8, 4.0), ojos='cierra' if 2.65 < t < tira else ('risa' if tira < t < 4.4 else 'abre'), salta=.05*campana(t, tira + .1, .15))
    def fx(e):
        o = {}; s = K(t, (.35, .05), (2.0, 1.0)); c = (garra_(e, 'D') + garra_(e, 'I'))/2 + V(0, .055, .03); q = en_pza(e, 'Mono', SITIO[6] + V(0, .048, .0)) if t < tira else recuerda(e, 'chal', t, tira, lambda: en_pza(e, 'Mono', SITIO[6] + V(0, .06, .02)))
        if .35 < t < tira: o['FxChaleco'] = dict(p=c*(1 - pon) + q*pon, g=(0, 10*f*tj, 0), s=(s*2.4 if t < 2.1 else 2.4 - 1.1*pon))
        elif tira <= t < 4.75: x, R = cae(t, tira, q, (-.9, 1.9, .9), (90, 30, 0), piso=.05, tarda=.9); o['FxChaleco'] = dict(p=x, g=R, s=1.3*lim((4.75 - t)*8))
        return o
    return q_(respira=resp(t, 2.5), pecho=(6*tj - 4*pon*(t < 3.2), 0, 3*math.sin(TAU*1.25*t)*tj), cab=(10*tj - K(t, (2.1, 0), (2.5, 14), (3.0, 12), (3.3, 0)), 0, 5*math.sin(TAU*.6*t)*tj), mira=KV(t, (0, (0, 0)), (.3, (0, -16)), (2.0, (0, -16)), (2.4, (0, 24)), (3.3, (0, 24)), (tira, (0, 24)), (tira + .35, (-26, 10), 'd'), (4.2, (-20, -20)), (4.7, (0, 0))), manos=M, pinza=(.25 + .25*f*tj, .25 - .25*f*tj), parp=(.12 + .9*parpadea(t, 1.2) + .30*pulso(t, 4.0, 4.15, 4.6, 4.8),)*2, feliz=(pulso(t, 2.55, 2.7, 3.3, 3.45),)*2, cejas=((.012*ena, -14*ena - 5),)*2, boca=('M', 1) if tira + .15 < t < 4.7 else ('S', 1), quel=.4 + .8*tj, cola=C_I, movil=t/5, crias=ni, ritmo=rit(5.0),
              nuca=dict(mira=(18*math.sin(TAU*t/2.5), 0), parp=.08), fx=junta(fx, corazones(t, 2.65, lambda e: en_pza(e, 'Mono', SITIO[6]) + V(0, .18, 0), 3)))

@clip('Limpia', 3.8, 'Idle')
def Limpia(t):
    """Le limpia la cara a Siete con la pinza mojada de saliva. Todas las mamás lo hacen."""
    aga = sube(t, .35, .75); fr = pulso(t, 1.35, 1.45, 2.45, 2.55); f = math.sin(TAU*5.5*t); vu = sube(t, 2.75, 3.15)
    D = mv(t, MI['D'], (.10, .40, garra((.075, 1.50, .13), (-.4, .1, -.5), (0, 1, .4), 'cabeza', codo=(1.3, .3, .1))), (.42, .85, garra((.115, .900, .560), (-.72, .10, .30), (.1, 1, .1), codo=(1.2, -.5, -.3))), (2.65, 3.10, garra((.075, 1.50, .13), (-.4, .1, -.5), (0, 1, .4), 'cabeza', codo=(1.3, .3, .1))), (3.2, 3.6, MI['D'])); I = mv(t, MI['I'], (.60, .95, garra((-.050, .990, .475), (.45, .55, -.35), (0, .5, 1), codo=(1.2, -.4, -.2))), (1.15, 1.38, garra((-.055 + .035*f, .925 + .02*math.cos(TAU*5.5*t), .585), (.85, .05, -.05), (0, 1, .1), codo=(1.2, -.5, -.3))), (2.6, 3.0, MI['I']))
    ni = ninos(t, 3.8, 'miran', (0, 0)); L = [(1 - sube(t, .38, .42), en('mono', SITIO[6], (0, 8, 0))), (sube(t, .38, .42), en('D', (0, -.015, .03), (0, 95, 0)))] if t < 2.95 else [(1 - sube(t, 2.95, 3.12), en('D', (0, -.015, .03), (0, 95, 0))), (sube(t, 2.95, 3.12), en('mono', SITIO[6], (0, 8, 0)))]
    ni[6].update(lugar=L, cab=(8*f*fr, 30*f*fr, 16*f*fr), ojos='cierra' if fr > .1 or t > 2.5 and t < 2.9 else 'abre', boca=.9*fr*(.6 + .4*f), pin=((10 + 40*abs(f)*fr, 60*fr), (10 + 40*abs(f)*fr, 60*fr)), capa=-20 - 20*f*fr, corre=t*4 if .5 < t < 2.9 else None)
    return q_(pecho=(4*aga, 0, 0), cab=(12*aga*(1 - vu), 0, -5*aga*(1 - vu)), mira=KV(t, (0, (0, 0)), (.35, (6, 24)), (.8, (4, -20)), (2.7, (4, -20)), (3.0, (6, 22)), (3.5, (0, 0))), manos=dict(D=D, I=I), pinza=(K(t, (.15, .2), (.33, .8), (.42, .30), (2.95, .30), (3.1, .8), (3.4, .15)), .08), boca=('O', 1.0 + .4*campana(t, 1.05, .12)) if .80 < t < 1.25 or 1.4 < t < 2.4 else ('S', 1), feliz=(pulso(t, 2.5, 2.62, 3.1, 3.3),)*2, cejas=((-.004*fr, 10*fr - 5),)*2, parp=(.12 + .9*parpadea(t, .9),)*2, bajo=(.3*fr, .3*fr), quel=.3 + .8*fr, crias=ni, movil=t/3.8, nuca=dict(mira=(0, -14), parp=.05), fx=junta(ting(t, 2.62, lambda e: en_pza(e, 'PinzaD', e.P['PinzaD'] + e.m.agarre['D']) + V(0, .12, .10), 1.0, 0), corazones(t, 2.7, lambda e: garra_(e, 'D') + V(0, .15, 0), 3), sudor(t, 9, 9)))

@clip('Arrulla', 4.0, 'Idle')
def Arrulla(t):
    """Mece la cuna y les canta; el móvil gira solo."""
    w = pulso(t, .2, .6, 3.4, 3.8); s = seno(t, 2.0); a = garra((.40, .80, -.10), (-.5, .1, -.8), (.2, 1, 0), 'cuerpo', codo=(1.3, .1, -.5)); ni = ninos(t, 4, 'calma'); [ni[i].update(ojos='cierra', cab=(16, 0, 12*s)) for i in range(4) if t > .9 + .25*i and t < 3.5]
    return q_(cad=(.030*s*w, -.01, 0), cadg=(0, 0, 3*s*w), pecho=(2, K(t, (0, 0), (.6, 26), (3.4, 26), (3.8, 0)), -4*s*w), cab=(6*w, K(t, (0, 0), (.6, 34), (3.4, 34), (3.8, 0)), 8*s*w), mira=(K(t, (0, 0), (.6, 22), (3.4, 22), (3.8, 0)), -8*w), parp=(.10 + .55*w,)*2, feliz=(0, 0), manos=dict(D=mv(t, MI['D'], (.15, .6, a), (3.4, 3.8, MI['D'])), I=MI['I']), cuna=(0, 9*s*w), boca=('O', .8 + .35*abs(math.sin(TAU*1.0*t))) if w > .5 else ('S', 1), cola=rabo((.10*s*w, 1.755, -.365), (.15*s*w, -.42, 1)), movil=2*t/4, crias=ni, nuca=dict(mira=(0, -16), parp=.15), ritmo=rit(4.0),
              fx=junta(lambda e: {f'FxNota{i}': dict(p=en_cab(e, (.20 + .10*math.sin(3*t + i), 1.10, .34)) + V(.10*math.sin(2.4*i + t*2), .60*u, .12*u), g=(0, 10*math.sin(t*3 + i), 12*math.sin(t*4 + i)), s=(.75 + .25*(i % 2))*lim(u*6)*lim((1 - u)*4)) for i in range(5) for u in [((t - .7 - .32*i)/1.5)] if 0 < u < 1}))

@clip('Duerme_loop', 4.0)
def Duerme(t):
    """Duerme toda ella... menos los ojos de la nuca, que siguen de guardia."""
    T = 4.0; a = resp(t, T/2); s = seno(t, T); ni = ninos(t, T, 'calma'); [ni[i].update(ojos='cierra', cab=(20 + 3*a, 0, (-1)**i*12), pin=((0, 0), (0, 0)), cola=(26, 0), hunde=.12) for i in range(6)]; ni[6].update(ojos='cierra', cab=(24, 0, 16), giro=(0, 0, 0), aplasta=.86 + .05*a, pin=((0, -10), (0, -10)), capa=0)
    return q_(respira=1.5*a, raiz=(0, -.215 + .012*a, 0), cadg=(0, 0, 0), rodillas=.5, pecho=(9 + 1.5*a, 0, 3), cab=(1 - 2*a, 4, 11 + 1.0*s), parp=(1.0, 1.0), cejas=((.004, -6),)*2, boca=('O', .55 + .35*a), manos=par((.150, .600, .420), (-.90, -.25, .35), (.10, 1, .10), codo=(1.1, -.4, -.45)), pinza=(.06, .06), cola=rabo((.10, 1.48 + .03*a, -.30), (0, -.75, .8), (.1, .3, -1)), colaf=.25, quel=.05, movil=t/T, cuna=(0, 2*s),
              nuca=dict(mira=(K(t, (0, -26), (.35, -26), (.7, 26, 's'), (2.0, 26), (2.35, 0), (2.9, 0), (3.2, -26), (4, -26)), 0), parp=.02 + .96*parpadea(t, 1.4, 2.62)), orejas=((-14, 26), (-14, 26)), crias=ni, ritmo=rit(T), fx=zetas(t, 2.0, (-.24, 1.06, .32)))


# ------------------------------------------------------------------------------ marchas (en el sitio; el juego pone el avance)
VEL = {}
def _marcha(nombre, v, h, n=4):
    T = n*h; VEL[nombre] = v
    def d(f): g = lambda t: f(t, t/T, T); g.__name__ = nombre; CLIPS[nombre] = (g, T, None); return g
    return d
@_marcha('Caminar_loop', .95, .24)
def Caminar(t, u, T):
    s = seno(u); c = seno(2*u); return q_(raiz=(0, -.012 + .014*abs(seno(u*2)), 0), cad=(.018*s, 0, 0), cadg=(1, 2*s, 2.0*s), pecho=(3, -5*s, -2.4*s), cab=(-2, 4*s, 1.5*s), pies=marcha(t, .95, .24), manos=dict(D=garra((.170 + .02*s, .690 + .02*c, .485), (-.72, .02, .69), (.1, 1, .1), codo=(1.1, -.55, -.45)), I=garra((-.170 + .02*s, .690 - .02*c, .485), (.72, .02, .69), (-.1, 1, .1), codo=(1.1, -.55, -.45))), parp=(.10 + .9*parpadea(u, .62),)*2, mira=(10*s, 0), cola=rabo((.06*s, 1.755 + .02*c, -.365), (.08*s, -.42, 1)), movil=u, cuna=(1.5*c, 4*s), nuca=dict(mira=(-22*s, 0), parp=.06), crias=ninos(t, T, 'calma'), ritmo=rit(T))
@_marcha('Correr_loop', 2.7, .115, 8)
def Correr(t, u, T):
    s = seno(4*u); c = seno(8*u); s1 = seno(u*4, 1, .25); return g_(raiz=(0, -.050 + .030*abs(math.sin(TAU*4*u)), 0), cad=(0, 0, 0), cadg=(7 + 2*c, 3*s, 2.5*s), pecho=(17 + 2*c, -5*s, -2*s), cab=(-18, 3*s, 0), pies=marcha(t, 2.7, .115, 1.04, alto=.11, talon=30), manos=dict(D=garra((.520, 1.02 + .05*s, .30 + .04*c), (.10, .80, .45), (.4, .5, -.8), codo=(1.2, -.4, -.5)), I=garra((-.520, 1.02 - .05*s, .30 + .04*c), (-.10, .80, .45), (-.4, .5, -.8), codo=(1.2, -.4, -.5))), pinza=(.5 + .4*s, .5 - .4*s), boca=('A', .55 + .2*c), cejas=((.012, 4),)*2, ceno=(6, 6), abre=1.05, cola=rabo((.07*s, 1.62 + .03*c, -.62), (.1*s, -.20, 1), (0, .3, -1)), colaf=.4, movil=4*u, cuna=(4*c, 5*s), viento=(0, 0, -5), nuca=dict(mira=(18*s1, 0), parp=.05), brinca=1.3, crias=ninos(t, T, 'fiesta', c4=dict(salta=.03*abs(math.sin(TAU*4*u)))), corcho=0.0, ritmo=rit(T))
@_marcha('Acecha_loop', .55, .30)
def Acecha(t, u, T):
    s = seno(u); c = seno(2*u); ni = ninos(t, T, 'miran', (0, 4)); [ni[i].update(hunde=.35) for i in range(6)]
    return g_(raiz=(0, -.115 + .010*c, 0), cadg=(3, 2*s, 1.5*s), pecho=(17, -4*s, 0), cab=(-17, 5*s, 3*s), pies=marcha(t, .55, .30, 1.08, alto=.06), mira=(14*s, 0), parp=(.34, .20), ceno=(12, 12), bajo=(.45, .45), boca=('S', 1), manos=par((.330, .840, .545), (-.42, .55, .60), (.3, .7, -.5), codo=(1.2, -.35, -.40)), pinza=(.45 + .35*c, .45 - .35*c), cola=rabo((.20 + .10*s, 1.62, -.10), (-.1 + .1*s, -.42, 1), (.1, .35, -1)), movil=u, crias=ni, ritmo=rit(T))
@_marcha('Retrocede_loop', -.90, .22)
def Retrocede(t, u, T):
    s = seno(u); c = seno(2*u); return g_(raiz=(0, -.040 + .014*abs(s), 0), cadg=(-3, -2*s, 2*s), pecho=(-2, 5*s, 0), cab=(0, -4*s, 0), pies=marcha(t, -.90, .22, 1.04), cola=rabo((.23 + .05*s, 1.70, -.08), (-.12, -.40, 1), (.1, .35, -1)), pinza=(.75 - .5*max(0, s), .75 - .5*max(0, -s)), movil=u, cuna=(0, 3*s), nuca=dict(mira=(18*s, 0), parp=.0, abre=1.08), crias=ninos(t, T, 'reto'), ritmo=rit(T))


# ------------------------------------------------------------------------------ verte, calmarse, retarte, recibir golpes
POP = 1.12
@clip('Te_vio', 1.9, 'Idle', 'Guardia', b=.30)
def Te_vio(t):
    """Te ve: tapa a los niños, saca el corcho (¡pop!) y se pone en guardia."""
    su_ = pulso(t, .10, .20, .62, .80); tira = sube(t, .72, POP); ab = sube(t, .15, .35)
    D = mv(t, MI['D'], (.10, .28, garra((.62, .98, .10), (.75, .45, .10), (0, .6, -.8), codo=(1, 0, -.6))), (.55, .82, garra((0, -.012, .012), (.35, .55, -.75), (0, 1, .5), 'punta', codo=(1.2, .5, -.3))) if t < POP else (0, .01, garra((.10, 1.62, .42), (.35, .55, -.75), (0, 1, .5), 'cuerpo', codo=(1.2, .5, -.3))), (POP + .06, 1.55, MG['D'])); D = D if t < POP else mv(t, garra((.16, 1.44, .44), (.10, .65, .60), (0, 1, .5), 'cuerpo', codo=(1.2, .5, -.3)), (POP + .05, 1.55, MG['D']))
    I = mv(t, MI['I'], (.10, .28, garra((-.62, .98, .10), (-.75, .45, .10), (0, .6, -.8), codo=(1, 0, -.6))), (.70, 1.2, MG['I'])); ni = ninos(t, 1.9, 'susto' if t < 1.15 else 'reto', w=lim(t*5 - .6))
    return q_(cad=(0, K(t, (0, 0), (.16, .045, 'd'), (.40, -.03), (1.0, -.05), (POP + .05, .03, 'd'), (1.6, -.055)), 0), pecho=(K(t, (0, 0), (.16, -13, 'd'), (.55, -6), (1.05, 6), (POP + .06, -10, 'd'), (1.6, 9)), 0, 0), cab=(K(t, (0, 0), (.16, -8, 'd'), (.6, -6), (1.0, 4), (1.6, -9)), 0, 6*tira*(t < POP)), abre=1 + .22*su_, pup=1 - .5*su_, parp=(.05 + .9*parpadea(t, .74), .05 + .9*parpadea(t, .74)), cejas=(tuple(KV(t, (0, (.004, -5)), (.18, (.045, -24), 'd'), (.7, (.03, -14)), (1.0, (-.006, 18)), (1.9, (-.004, 17)))),)*2, ceno=(13*sube(t, .8, 1.1),)*2, boca=('A', 1.0) if .10 < t < .66 else ('M', 1), manos=dict(D=D, I=I), pinza=(K(t, (.1, .18), (.25, .95), (.7, .6), (.85, .12), (POP, .12), (POP + .06, .9), (1.6, .85)), K(t, (.1, .18), (.25, .95), (1.3, .7))), corcho=1.0 if t < POP else 0.0,
              cola=rc(t, (0, C_I), (.20, rabo((0, 1.84, -.40), (0, .05, 1), en='cuerpo'), 'd'), (.62, rabo((0, 1.68, -.10), (0, -.42, 1))), (POP - .04, rabo((0, 1.72 + .008*math.sin(t*60), -.16), (0, -.42, 1))), (POP + .10, rabo((.05, 1.85, -.36), (0, .15, 1)), 'd'), (1.6, C_G)), colaf=.6, quel=1.2, orejas=((-30*su_, -10*su_),)*2, nuca=dict(mira=(0, 0), parp=0, abre=1 + .2*su_), brinca=1.2, crias=ni, pies=patea(t, lambda u: (0, 0, 0), .16, desde=.7, abre=lambda u: 1 + .07*sube(u, .75, 1.0)),
              fx=junta(aviso(t, .14, (-.02, 1.92, .16)), lambda e: estrella(t, POP, recuerda(e, 'pop', t, POP, lambda: punta_(e)), 0, 1.3, .30), lambda e: gotas(t, POP, recuerda(e, 'pop2', t, POP, lambda: punta_(e)), 4, tam=.4, fuerza=1.4, abre=.6), lambda e: brillos(t, POP + .02, recuerda(e, 'pop3', t, POP, lambda: punta_(e)), 3, 0, .22)))

@clip('Se_calma', 2.0, 'Guardia', 'Idle', b=.34)
def Se_calma(t):
    """Se te pierde de vista: pasa revista, vuelve a poner el corcho y suspira."""
    mete = .98; D = mv(t, MG['D'], (.30, .80, garra((0, .0, .035), (.35, .55, -.75), (0, 1, .5), 'punta', codo=(1.2, .5, -.3))), (1.15, 1.60, MI['D'])); I = mv(t, MG['I'], (.20, .60, garra((-.30, 1.02, .45), (.45, .75, .1), (0, .4, 1), codo=(1.2, -.4, -.2))), (.80, 1.25, MI['I']))
    return g_(cad=(0, K(t, (0, -.055), (.9, -.02), (mete, -.03), (1.1, .0)), 0), pecho=(K(t, (0, 9), (.6, 0), (mete, 4, 'a'), (1.3, -5), (1.7, 3)), K(t, (0, 0), (.3, -14), (.6, 14), (.85, 0)), 0), cab=(K(t, (0, -9), (.5, 0), (1.35, -10), (1.75, 6), (2, 0)), K(t, (0, 0), (.3, -30), (.6, 30), (.85, 0)), 0), mira=KV(t, (0, (0, 0)), (.28, (-24, 0)), (.58, (24, 0)), (.82, (6, 22)), (1.15, (4, 20)), (1.4, (0, 0))), manos=dict(D=D, I=I), pinza=(K(t, (0, .85), (.5, .4), (.8, .15), (1.15, .15), (1.25, .5), (1.6, .12)), K(t, (0, .7), (.6, .1), (1.3, .18))), corcho=0.0 if t < mete else 1.0, ceno=(13*(1 - sube(t, .6, .9)),)*2, cejas=(tuple(KV(t, (0, (-.004, 17)), (.8, (.01, 0)), (1.3, (.02, -14)), (1.8, (.004, -5)))),)*2, bajo=(0, 0), parp=(.1 + .8*pulso(t, 1.25, 1.38, 1.62, 1.8),)*2, boca=('M', 1) if t < 1.15 else (('O', .8 + .4*pulso(t, 1.3, 1.4, 1.6, 1.7)) if t < 1.72 else ('S', 1)),
              cola=rc(t, (0, C_G), (.72, rabo((0, 1.66, -.10), (0, -.42, 1))), (mete, rabo((0, 1.66, -.10), (0, -.42, 1))), (mete + .05, rabo((0, 1.60, -.12), (0, -.42, 1)), 'a'), (1.5, C_I)), colaf=.6, pies=patea(t, lambda u: (0, 0, 0), .16, desde=1.1, abre=lambda u: 1 + .07*(1 - sube(u, 1.15, 1.4))), crias=ninos(t, 2.0, 'miran' if t < 1.2 else 'calma', (0, 0)), quel=.5, fx=junta(lambda e: estrella(t, mete, punta_(e), 0, .7, .22), lambda e: vapor(t, 1.36, en_cab(e, (0, .94, .40)), 2, 0, .45, .7, .10)))

@clip('Burla', 2.6, 'Guardia')
def Burla(t):
    """Te reta: pinza en la cintura, «no, no, no» con la otra, y los siete la copian."""
    w = pulso(t, .15, .45, 2.1, 2.45); f = math.sin(TAU*2.4*(t - .4)); ni = ninos(t, 2.6, 'reto'); [ni[i].update(cab=(-4, -MIRA[i]*.6, 12*math.sin(TAU*2.4*(t - .5 - .04*i))*w), pin=((10, 30), (10 + 0*i, 95 + 25*math.sin(TAU*2.4*(t - .5 - .04*i)))), boca=.6*(math.sin(t*20 + i) > 0)) for i in (0, 1, 2, 3, 5, 6)]
    return g_(cad=(.02*f*w, -.03, 0), cadg=(0, 0, 2.5*f*w), pecho=(6 + 5*w, -10*w, 0), cab=(-8, 8*w + 7*f*w, 8*f*w), manos=dict(D=mv(t, MG['D'], (.12, .45, garra((.340 + .11*f*w, 1.110, .560), (-.05 + .42*f, 1, .15), (.0, .1, -1), codo=(1.2, -.5, -.2))), (2.1, 2.45, MG['D'])), I=mv(t, MG['I'], (.12, .45, MJ['I']), (2.1, 2.45, MG['I']))), pinza=(.05*w + .85*(1 - w), .10), parp=(.30, .30), ceno=(10, 10), cejas=((.02*w, 12), (-.004, 17)), boca=('A', .35 + .55*abs(math.sin(t*13))) if .35 < t < 2.2 else ('M', 1), quel=1.0, cola=rabo((.23 + .10*f*w, 1.72, -.10), (-.1 + .3*f*w, -.40, 1), (.1, .35, -1)), crias=ni, movil=2*t/2.6, nuca=dict(mira=(0, 0), parp=.2))

@clip('Golpe', .5, 'Guardia', a=.04, b=.16)
def Golpe(t):
    k = K(t, (0, 0), (.06, 1, 'd'), (.5, 0)); return g_(raiz=(0, 0, -.07*k), pecho=(9 - 22*k, 14*k, -6*k), cab=(-9 - 10*k, -16*k, 10*k), abre=1 - .3*k, parp=(.14 + .8*k, .14 + .5*k), cejas=((.02*k, 17 - 30*k),)*2, boca=('O', 1.2) if k > .3 else ('M', 1), manos={l: dict(MG[l], p=su(MG[l]['p'], (0, .05, -.16), k)) for l in 'DI'}, cola=rabo((.230 + .10*k, 1.690 + .05*k, -.060 - .20*k), (-.12, -.20, 1), (.1, .35, -1)), brinca=1.6, crias=ninos(t, .5, 'susto', w=k), fx=junta(estrella(t, .03, (.10, .80, .42), 0, .9, .2)))
@clip('Golpe_fuerte', 1.1, 'Guardia', a=.04, b=.24)
def Golpe_fuerte(t):
    """El golpazo la corre hacia atrás; abraza la cuna antes que nada."""
    k = K(t, (0, 0), (.08, 1, 'd'), (.55, .8), (1.0, 0)); B = lambda u: (0, K(u, (0, 0), (.30, -.42, 'd'), (.55, -.42), (1.0, 0)), 0); a = par((.36, .90, -.12), (-.75, -.1, -.62), (0, 1, 0), 'cuerpo', codo=(1.3, .1, -.5))
    return g_(**anda(t, B, .11, y=-.03*k, abre=1.07), cad=(0, -.055, 0), pecho=(9 - 30*k, 0, 9*k), cab=(-9 - 6*k, 20*k, -12*k), abre=1 + .14*k, pup=1 - .4*k, cejas=((.03*k, 17 - 42*k),)*2, ceno=(13*(1 - k),)*2, boca=('A', .9) if t < .7 else ('M', 1), manos={l: mv(t, MG[l], (.05, .22, a[l]), (.60, .92, MG[l])) for l in 'DI'}, cola=rc(t, (0, C_G), (.10, rabo((.30, 1.72, -.50), (0, .3, 1)), 'd'), (.6, rabo((.1, 1.45, -.25), (0, -.8, .6))), (1.0, C_G)), brinca=1.8, crias=ninos(t, 1.1, 'susto', w=min(1, 2*k)), fx=junta(estrella(t, .03, (0, .85, .45), 0, 1.5, .26), trozos(t, .06, (0, .1, .3), 4, tam=.5, fuerza=1.6), puff(t, .10, (0, .04, -.6), 0, 6, .8, .4)))
@clip('Mareado_loop', 2.0)
def Mareado(t):
    T = 2.0; s, c = seno(t, T), seno(t, T, .25); ni = ninos(t, T, 'calma'); [ni[i].update(cab=(8*c, 0, 22*seno(t, T, .1*i)), giro=(0, 0, 6*s)) for i in (0, 1, 2, 3, 5, 6)]
    return g_(cad=(.05*s, -.075 + .012*c, .03*c), cadg=(3*c, 0, 6*s), pecho=(12 + 5*c, 0, -9*s), cab=(4 + 6*c, 0, 15*s), mareo=1.0, parp=(.0, .0), ceno=(0, 0), cejas=((.02, -14),)*2, boca=('M', 1), manos=dict(D=garra((.44 + .06*c, .62 + .03*s, .40), (.1, -.35, .9), (.3, 1, 0), codo=(1, -.4, -.5)), I=garra((-.44 + .06*c, .66 - .03*s, .36), (-.1, -.45, .9), (-.3, 1, 0), codo=(1, -.4, -.5))), pinza=(.25, .3), cola=rabo((.18*s, 1.44 + .05*c, -.42 + .08*c), (.4*s, -.8, .5), (0, .3, -1)), colaf=.2, movil=2*t/T, orejas=((-16, 24), (-16, 24)), nuca=dict(mira=(26*s, 16*c), parp=.35), crias=ni, ritmo=rit(T), quel=.4,
              fx=lambda e: {f'FxBrillo{i}': dict(p=en_cab(e, (0, 1.30, .08)) + V(.38*math.sin(TAU*(t/T + i/3)), .05*math.sin(TAU*(2*t/T + i/3)) + .14, .38*math.cos(TAU*(t/T + i/3))), g=(0, -20, 180*t/T*2), s=.62) for i in range(3)})


# ------------------------------------------------------------------------------ ganarte y morir
@clip('Celebra', 4.2, 'Guardia', 'Idle', b=.36)
def Celebra(t):
    """Te ganó, así que ahora también eres su hijo: te tapa con una manta y te da palmaditas."""
    va = lambda u: (0, K(u, (.15, 0), (.75, .55), (3.2, .55), (3.85, 0)), 0); ta = sube(t, .75, 1.15); pal = pulso(t, 1.35, 1.5, 2.5, 2.7); f = abs(math.sin(TAU*1.7*(t - 1.35)))
    arr = par((.30, 1.42, .55), (-.15, .85, .45), (0, .4, -1), codo=(1.2, -.2, -.3)); so = par((.26, .52, .96), (-.35, -.35, .85), (.1, 1, .2), codo=(1.2, .2, -.2)); pa = dict(D=garra((.06, .50 + .10*f, .98), (-.1, -.42, .9), (0, 1, .3), codo=(1.2, .2, -.2)), I=MI['I'])
    M = {l: mv(t, MG[l], (.20, .60, arr[l]), (.80, 1.12, so[l]), (1.18, 1.42, pa[l]), (2.6, 3.0, MI[l])) for l in 'DI'}; ni = ninos(t, 4.2, 'miran', (0, -10)); [ni[i].update(ojos='risa', boca=.7*(t % .4 < .2), salta=.05*abs(math.sin(t*9 + i))) for i in (0, 1, 2, 3, 5, 6) if 1.3 < t < 3.2]
    P0 = V(0, 0, 1.62)
    def fx(e):
        o = {}
        if .30 < t < 3.75: c = (garra_(e, 'D') + garra_(e, 'I'))/2 + V(0, .02, .12); o['FxManta'] = dict(p=c*(1 - ta) + (P0)*ta + V(0, .25*math.sin(math.pi*ta), 0), g=(K(t, (.3, -60), (.75, -50), (1.15, 0)), 0, 0), s=np.array([1, 1 - .12*f*pal, 1])*K(t, (.30, .1), (.55, .95, 'r'), (1.1, 1.0))*lim((3.75 - t)*7))
        return o
    return g_(**anda(t, va, .15, y=0), cad=(0, -.02, 0), pecho=(K(t, (0, 9), (.6, -8), (1.1, 26, 'a'), (2.6, 24), (3.1, 0)), 0, 0), cab=(K(t, (0, -9), (.6, 0), (1.1, 0), (2.6, 2), (3.1, 0)), 0, 7*math.sin(t*3)*pal), mira=KV(t, (0, (0, 0)), (.5, (0, 10)), (1.1, (0, -18)), (3.2, (0, -14)), (3.7, (0, 0))), feliz=(pulso(t, 1.45, 1.6, 2.9, 3.1),)*2, parp=(.1, .1), ceno=(13*(1 - sube(t, .2, .6)),)*2, cejas=((.012, -10*sube(t, .2, .6)),)*2, manos=M, pinza=(K(t, (0, .85), (.5, .15), (1.1, .15), (1.2, .5), (1.4, .05), (2.6, .05), (3, .12)), K(t, (0, .7), (.5, .15), (1.1, .15), (1.2, .5), (1.5, .18))), corcho=0.0 if t < 3.2 else 1.0, boca=('S', 1) if t < 1.4 or t > 2.6 else ('O', .7 + .4*f), cola=rc(t, (0, C_G), (.8, C_I), (4.2, C_I)), crias=ni, movil=t/4.2, bajo=(0, 0), nuca=dict(mira=(0, 0), parp=.1), fx=junta(fx, puff(t, 1.13, P0 + V(0, .03, 0), 0, 8, .6, .55), corazones(t, 1.5, lambda e: P0 + V(0, .45, 0), 5, .2, 1.2)))

LUG = [V(-.52, 0, 1.10), V(-.20, 0, 1.34), V(.16, 0, 1.36), V(.50, 0, 1.12), V(-.16, .0, .90), V(.72, 0, .82), V(.0, 0, 0)]          # la guardia de los siete frente a mamá
MA = np.array([-.50, 0, .95]); TIPM = V(.80, .115, .20)          # dónde queda el aguijón, acostado, para el corcho de Siete
C_M = rabo((.930, .105, -.030), (-.30, -.02, .95), (1, .12, -.35))
def _muerte(t, vivo=1.0):
    """La postura tendida: echada, con la cola alrededor de sus hijos."""
    a = resp(t, 3.2)*.3*vivo; return dict(respira=a, raiz=(0, -.285, 0), cad=(0, 0, 0), cadg=(0, 0, 3), rodillas=.9, pecho=(60, 0, 8), cab=(-62, -14, 16), manos=dict(D=garra((.44, .10, .86), (-.35, -.05, .9), (.1, 1, 0), 'mundo', codo=(1.2, .3, -.2)), I=garra((-.50, .10, .72), (.25, -.05, .9), (-.1, 1, 0), 'mundo', codo=(1.2, .3, -.2))), pinza=(.18, .12), parp=(1.0, 1.0), cejas=((.010, -12),)*2, ceno=(0, 0), bajo=(0, 0), boca=('S', 1), cola=C_M, colaf=.85, quel=.05, orejas=((-20, 28), (-20, 28)), nuca=dict(mira=(0, 0), parp=1.0))
def _guardia_hijos(t, T, i):
    """Cada uno en su puesto: seis con los puños arriba y Cinco durmiendo contra la cara de mamá."""
    c = max(1, round(T*1.1)); s = seno(t*c, T, .17*i); yaw = [-24, -8, 8, 26, 160, 50, 0][i]
    if i == 4: return dict(lugar=mu(LUG[4], (0, yaw, 0)), ojos='cierra', cab=(20, 0, 14), cola=(24, 0), aplasta=1 + .045*seno(t*max(1, round(T/2.4)), T))
    return dict(lugar=mu(LUG[i], (0, yaw, 0)), cab=(-10 + 3*s, 9*s, 0), pin=((8, 70 + 22*s), (8, 70 - 22*s)), cola=(-8 + 8*s, 0), salta=.010*abs(s), boca=.25 if i == 1 else 0.0)
CORCHA = 4.55
@clip('Muerte', 6.0, 'Guardia', None)
def Muerte(t):
    """Se echa despacito para no despertar a Cinco. Y esta vez son los siete los que la cuidan: la tapan, montan guardia y Siete le pone el corcho."""
    tam_ = K(t, (0, 0), (.15, 1, 'd'), (.9, .5), (1.4, 0)); ech = sube(t, 1.0, 1.75); M = _muerte(t); w = suave(lim((t - .95)/.95)); P0 = dict(raiz=(.05*math.sin(t*6)*tam_, 0, -.10*tam_), pecho=(9 - 24*tam_ + 10*sube(t, .4, .9), 8*math.sin(t*7)*tam_, 6*math.sin(t*5)*tam_), cab=(-9 + 12*sube(t, .3, .8), -50*pulso(t, .45, .65, .95, 1.15), 0), parp=(K(t, (0, .1), (.15, .8), (.3, .3), (.9, .5), (1.6, 1.0)),)*2, cejas=((.02, -18),)*2, boca=('O', 1.1) if t < .35 else ('S', 1), ceno=(0, 0), manos={l: mv(t, MG[l], (.1, .6, par((.30, .62, .42), (-.4, -.5, .7), (.1, 1, .1))[l])) for l in 'DI'}, cola=rc(t, (0, C_G), (.2, rabo((.30, 1.74, -.40), (0, .2, 1)), 'd'), (.95, rabo((.20, 1.45, -.30), (0, -.7, .7)))), pinza=(.3, .3), corcho=0.0)
    p = _funde(g_(**P0), g_(**M), w); p['pies'] = patea(t, lambda u: (0, 0, 0), .18, desde=.4, abre=lambda u: 1.07 + .10*sube(u, 1.0, 1.5)); p['colaf'] = .55 + .3*w; p['corcho'] = 0.0 if t < CORCHA else 1.0; p['brinca'] = 1.0
    if t < 1.15: p['crias'] = ninos(t, 6, 'susto' if t < .5 else 'miran', (0, 20))
    else:
        o = {}; T1 = [1.95, 2.10, 2.02, 2.20, 2.40, 2.30]
        for i in range(6):
            a, b = T1[i], T1[i] + .45; d = LUG[i]; med = V(d[0]*.9 + .25*np.sign(d[0] + .01), 0, .30); g = _guardia_hijos(t, 6, i)
            if t < b: o[i] = {**ninos(t, 6, 'miran', (0, 10))[i], **baja(t, i, a, b, med, 0, .22, ojos='cierra' if i == 4 else 'abre')}; o[i]['hunde'] = .0
            else: q, yw, fa = camina(t, b + .05, b + .95, med, d); w2 = sube(t, b + .90, b + 1.15); g0 = g['lugar']['g'][1]; o[i] = {**g, 'lugar': mu(q, (0, yw + (g0 - yw)*w2, 0)), 'corre': fa}; o[i]['pin'] = tuple(tuple(np.array(x)*w2) for x in g.get('pin', ((0, 0), (0, 0)))) if i != 4 else ((0, 0), (0, 0))
        # Siete baja por la cola con el corcho
        g = ninos(t, 6, 'miran')[6]
        if t < 2.7: o[6] = dict(g, cab=(25, 0, 10*math.sin(t*3)), pin=((10, 10), (10, 10)))
        elif t < 3.2: o[6] = {**g, **baja(t, 6, 2.7, 3.2, (.42, 0, .55), 40, .30)}
        elif t < 4.15: q, yw, fa = camina(t, 3.25, 4.10, (.42, 0, .55), (.62, 0, .46)); o[6] = dict(g, lugar=mu(q, (0, 105, 0)), corre=fa, cab=(-8, 0, 0))
        else: k = campana(t, CORCHA, .14); o[6] = dict(g, lugar=mu((.62 + .03*k, 0, .46), (0, 105 + K(t, (4.75, 0), (5.1, -85)), 0)), salta=.05*k, pin=((0, 60 + 40*k), (0, 60 + 40*k)) if t < 4.8 else ((10, 90*sube(t, 5.1, 5.3)), (0, 0)), ojos='cierra' if k > .3 else 'abre', capa=-20 - 20*k)
        p['crias'] = o
    def fx(e):
        o = {}
        if t > 3.45: u = lim((t - 3.45)/.75); q = V(0, .30 + .05, -.18); o['FxManta'] = dict(p=mz(V(0, .62, .55), V(0, .235, -.02), suave(u)) + V(0, .22*math.sin(math.pi*u), 0), g=(K(t, (3.45, -35), (4.2, 5)), 0, 3), s=np.array([1.12, 1.0, 1.02])*lim(u*4 + .05))
        return o
    p['fx'] = junta(estrella(t, .05, (0, .9, .4), 0, 1.5, .28), puff(t, 1.72, (0, .04, .5), 0, 8, .8, .6), lambda e: estrella(t, CORCHA, punta_(e), 1, .55, .22), lambda e: brillos(t, CORCHA + .02, punta_(e) + V(0, .1, 0), 2, 0, .14, tam=.6), fx, corazones(t, 5.1, V(-.05, .62, .95), 3, .22, 1.2, .35, .8, .08)); p['movil'] = .12*t; return p
@clip('Derrotado_loop', 3.2)
def Derrotado(t):
    T = 3.2; p = g_(**_muerte(t)); p['pies'] = patea(9, lambda u: (0, 0, 0), .18, abre=1.17); p['corcho'] = 1.0; o = {i: _guardia_hijos(t, T, i) for i in range(6)}; o[6] = dict(ninos(t, T, 'miran')[6], lugar=mu((.62, 0, .46), (0, 20, 0)), pin=((10, 90 + 8*seno(t, T/2)), (0, 0)), cab=(-6, 12*seno(t, T), 0)); p['crias'] = o; p['movil'] = t/T; p['ritmo'] = rit(T); p['colaf'] = .85
    p['fx'] = junta({'FxManta': dict(p=V(0, .235 + .006*resp(t, T), -.02), g=(5, 0, 3), s=(1.12, 1.0, 1.02))}); return p
Muerte.vuelve = None
