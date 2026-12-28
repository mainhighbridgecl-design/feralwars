"""Lo que hace el Águila valkiria cuando no está atacando: sus gracias, sus marchas, el vuelo, los golpes que recibe y la muerte (motor: valkiria_actor.py).

Todo sale del adjetivo. Brunilda es la última valkiria de los Picos del Aullido y se toma la épica muy en serio: cada pelea es un examen y nadie aprueba.
Tres chistes se repiten: es un águila, pero todos le dicen gallina (y cuando se enoja de verdad se le escapa un cacareo que tapa con la mano); Chisme, la
ardilla del hombro, inventa la mitad de lo que le cuenta al oído; y la lista de los héroes no dignos es larguísima. Se cierra en la muerte: el pergamino se
desenrolla entero, en el último renglón dice BRUNILDA y se abre el puente para ella.
"""
import math
import numpy as np
import actor
from prismas import *
from valkiria_actor import *
from actor import polvo, estrella, _lista, vuela, cae, cadena
X, Y, Z = X_, Y_, Z_

# ------------------------------------------------------------------------------ ayudas
def mu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('mundo', tuple(float(x) for x in p), g, s)
def en(e, p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar(e, tuple(float(x) for x in p), g, s)
def mv(t, A, *pasos): return cadena(t, A, *[(a, b, dict(B) if isinstance(B, dict) else [(w, dict(q)) for w, q in B]) for a, b, B in pasos])
def resp(t, T=2.8, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .10) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def K(t, *k): return float(ks(t, *k))
def KV(t, *k): return tuple(float(x) for x in ks(t, *k))
def su(a, b, w=1.0): return tuple(x + y*w for x, y in zip(a, b))
def marco3(y, z): y = uni(np.asarray(y, float)); z = np.asarray(z, float); z = z - y*np.dot(z, y); z = uni(z) if np.linalg.norm(z) > 1e-3 else uni(V(.02, .3, 1) - y*np.dot(V(.02, .3, 1), y)); return np.column_stack([cruz(y, z), y, z])
def lz(p, d, z=(0, .25, 1), e='mundo'): return en(e, p, marco3(d, z))          # la lanza: dónde se agarra y hacia dónde apunta
def esc(p, n, up=(0, 1, 0), e='mundo'): n = uni(np.asarray(n, float)); x = uni(cruz(np.asarray(up, float), n)); return en(e, p, np.column_stack([x, cruz(n, x), n]))          # el escudo: dónde está y hacia dónde mira
def pa(l, p, dedos, cara, e='pecho', codo=(1, -.55, -.75)): R = palma(1 if l == 'D' else -1, dedos, cara); return mano(tuple(np.asarray(p, float) - R @ OFF[l]), e, R, codo=codo)          # la palma en p
OFF = dict(D=V(-.0432, 0, .0744), I=V(.0432, 0, .0744))
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f
def en_pza(e, n, p): return e.pos[n] + e.W[n] @ (np.asarray(p, float) - e.P[n])
def en_cab(e, p): return en_pza(e, 'Cabeza', p)
def punta_(e, y=1.03): return e._en('lanza')[1]((0, y, 0))
def recuerda(e, clave, t, t0, fn):
    """Mide algo una sola vez, en el momento t0, y lo sigue contestando después."""
    M = e.__dict__.setdefault('mem', {})
    if t < t0: M.pop(clave, None); return fn()
    if clave not in M: M[clave] = fn()
    return M[clave]
def lleva_a(d): return lleva(Z, uni(np.asarray(d, float)))
def rit(T): return dict(mareo=TAU*max(1, round(7.5*T/TAU))/T, lengua=TAU*max(1, round(9*T/TAU))/T)
def dice(t, *S, d=.15, amp=24):
    """La boca con las sílabas: S = segundos en que empieza cada una."""
    return amp*max([math.sin(math.pi*lim((t - s)/d))**.7 for s in S if s <= t <= s + d] + [0.0])
def serie(t0, n, paso=.17): return [t0 + paso*i for i in range(n)]

# ------------------------------------------------------------------------------ Chisme
def ch(t, T=4.0, animo='calma', **k):
    """Qué hace la ardilla en la hombrera. animo: calma, alerta, cuenta (al oído), apunta (al rival), fiesta, susto, risa, silba, duerme, tapa (se tapa los ojos)."""
    c = lambda s: max(1, round(T/s)); s1, s2 = seno(t*c(2.1), T), seno(t*c(1.3), T, .3); ti = math.sin(TAU*t*c(.36)/T); q = dict(giro=(0, 6*s1, 2*s2), cab=(3*s2, 26*s1, 6*s2), brazos=((28, 8), (28, 8)), cola=(4*s1, 5*s2), aplasta=1 + .015*ti)
    if animo == 'alerta': q.update(giro=(8, 10, 0), cab=(-8, 14 + 4*s1, 3*s2), brazos=((52 + 6*ti, 6), (50 - 6*ti, 6)), cola=(-14 + 5*s2, 4*s1))
    elif animo == 'cuenta': j = abs(math.sin(math.pi*t*c(.17)/T)); q.update(giro=(6, 62, -13), cab=(-12, 6 + 4*s1, 0), brazos=((104, 34), (92, -20)), boca=.3 + .8*j, cola=(8*ti, 10*s1), aplasta=1 + .02*j)
    elif animo == 'apunta': j = abs(math.sin(math.pi*t*c(.19)/T)); q.update(giro=(14, 22, 0), cab=(-4, -4, 4*s1), brazos=((88 + 5*ti, 4), (24, 26)), boca=.3 + .8*j, cola=(-12 + 8*ti, 4*s1))
    elif animo == 'fiesta': h = abs(math.sin(math.pi*t*c(.38)/T)); q.update(salta=.050*h, ojos='risa', boca=1.0, brazos=((160 + 14*ti, 20), (160 - 14*ti, 20)), cab=(-12, 10*s1, 8*s2), cola=(14*ti, 12*s1), aplasta=.93 + .12*h)
    elif animo == 'susto': q.update(giro=(-10, 0, 2.2*math.sin(TAU*t*c(.10)/T)), cab=(8, 0, 0), brazos=((120, -24), (120, -24)), boca=.5, cola=(-30, 0), aplasta=.90)
    elif animo == 'risa': j = abs(math.sin(math.pi*t*c(.15)/T)); q.update(giro=(6*j, 10, 4*s1), cab=(-6 - 8*j, 8, 6*s2), brazos=((108, -20), (30, 14)), ojos='risa', boca=.7 + .3*j, cola=(6*ti, 4*s1), aplasta=1 - .05*j)
    elif animo == 'silba': q.update(giro=(0, -46, 0), cab=(-20, -34 + 6*s1, 6*s2), brazos=((-24, 16), (-24, 16)), boca=.35, cola=(6*s1, 14*s2))
    elif animo == 'duerme': q.update(ojos='cierra', giro=(8, 40, -10), cab=(22 + 3*resp(t, T/c(2.0)), 12, -8), brazos=((60, -16), (60, -16)), aplasta=.93 + .05*resp(t, T/c(2.0)), cola=(6, 0))
    elif animo == 'tapa': q.update(giro=(4, 0, 1.5*ti), cab=(10, 0, 0), brazos=((132, -30), (132, -30)), cola=(-22, 0), aplasta=.92)
    elif animo == 'agarra': q.update(giro=(20, 0, 3*ti), cab=(-18, 0, 4*s1), brazos=((70, -10), (70, -10)), cola=(-34 + 6*ti, 6*s1), boca=.8, aplasta=.90)
    q.update(k); return ardi(**q)
CASA = en('hombrera', (-.268, 1.037, -.012))
def brinco(t, t0, t1, de, a, alto=.30, **k):
    """La ardilla salta de un lugar a otro."""
    u = lim((t - t0)/(t1 - t0)); return dict(k, lugar=[(1 - suave(u), de), (suave(u), a)], salta=alto*4*u*(1 - u), aplasta=1 - .22*campana(t, t0, .10) - .24*campana(t, t1 + .03, .10) + .10*math.sin(math.pi*u))

# ------------------------------------------------------------------------------ alas
def bate(ph, amp=34, abre=1.0, base=6, barre=0.0, pliega=.20, **k):
    """Un aletazo: ph = 0 arranca subiendo. Las puntas se atrasan y al subir el ala se recoge un poco."""
    s, v = math.sin(ph), math.cos(ph); return ala(abre*(1 - pliega*max(0.0, v)), alza=base + amp*s, codo=-.34*amp*v, muneca=-.46*amp*v, barre=barre + 7*v, comba=-13*v, **k)
CAPA_ = lambda a=0.0, w=0.0: ala(.015*a, alza=.6*a, barre=1.2*w)
AG = ala(.40, alza=16, barre=6, codo=6, muneca=-6)          # en guardia: a medio abrir

# ------------------------------------------------------------------------------ posturas
LI = mu((.485, .645, .16)); EI = mu((-.45, .56, .10), (8, -52, 0)); PI = dict(D=pie(.02, 0, 0, 0, 14), I=pie(-.02, 0, .02, 0, -16)); MI = dict(D=toma('Lanza', .10), I=toma('Escudo'))
LG = lz((.330, .800, .150), (-.10, .10, 1), (0, 1, -.1), 'pecho'); EG = esc((-.250, .775, .330), (-.18, .04, 1), e='pecho'); PG = dict(D=pie(.050, 0, -.120, 6, 38), I=pie(-.035, 0, .125, 0, -8))
QUI = con(cadg=(0, 4, 0), pecho=(-3, -4, 0), cab=(2, 0, 0), pies=PI, lanza=LI, manos=MI, escudo=EI, alas=ala(0), parp=(.22, .22), ceno=(16, 16))
QG = con(cad=(0, -.050, .0), cadg=(3, -10, 0), pecho=(7, 4, 0), cab=(-5, 6, 0), pies=PG, lanza=LG, manos=dict(D=toma('Lanza', .0, codo=(1, -.35, -.9)), I=toma('Escudo')), escudo=EG, alas=AG, alitas=(10, 8), parp=(.20, .20), ceno=(26, 26), bajo=(.25, .25), cejas=((-.004, 8), (-.004, 8)), luzl=.0)
def q_(b=None, **k): return con(QUI if b is None else b, **k)
def g_(**k): return con(QG, **k)
CLAVA = mu((.500, .625, .150), (0, 0, -3))          # la lanza parada sola, con el regatón en la roca
APOYA = esc((-.400, .285, .190), (-.55, .30, .85))          # el escudo parado en el suelo, apoyado en la pierna

# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 1.86, .05), dura=.8, tam=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxAviso': dict(p=V(*c) + V(0, .03*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=tam*K(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002)))}
def zetas(t, T, c=(.14, 1.55, .20)):
    out = {}
    for i in range(3): u = (t/T + i/3) % 1.0; out[f'FxZeta{i}'] = dict(p=V(*c) + V(.18*u + .04*math.sin(u*TAU), .46*u, 0), g=(0, -20, 14*math.sin(u*TAU)), s=(.6 + .8*u)*lim(u*6)*lim((1 - u)*4))
    return out
def brillos(t, t0, c, n=3, n0=0, R=.30, dura=.5, cada=.08, tam=1.0):
    def f(e):
        out = {}
        for i in range(n):
            u = (t - t0 - i*cada)/dura
            if 0 <= u <= 1: a = 2.4*i + .7; out[f'FxBrillo{(n0 + i) % 6}'] = dict(p=(c(e) if callable(c) else np.asarray(c, float)) + V(math.sin(a)*R, math.cos(a)*R*.8, .08), g=(0, -20, 90*u), s=max(.002, tam*(1 - .22*(i % 3))*math.sin(math.pi*u)**.7))
        return out
    return f
def ting(t, t0, donde, tam=1.0, i=0, dura=.45):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return lambda e: {f'FxBrillo{i}': dict(p=donde(e) if callable(donde) else V(*donde), g=(0, -20, 90*u), s=max(.002, tam*math.sin(math.pi*u)**.7))}
def notas(t, a, b, donde, n=5, dura=1.5, dire=(.32, .55, .10), tam=1.0, n0=0):
    """Notas que van saliendo una detrás de otra entre los segundos a y b."""
    def f(e):
        o = {}
        for i in range(n):
            s0 = a + dura*i/n; k = math.floor((t - s0)/dura); u = (t - s0)/dura - k; nace = s0 + k*dura
            if t >= s0 and nace < b: o[f'FxNota{(n0 + i) % 6}'] = dict(p=(donde(e) if callable(donde) else V(*donde)) + V(*dire)*u + V(.07*math.sin(u*8 + i*2), 0, 0), g=(0, -15, 16*math.sin(u*7 + i)), s=max(.002, tam*lim(u*7)*lim((1 - u)*3)))
        return o
    return f
def onda(t, t0, c, R=1.0, dura=.55, alto=1.0, k=0, g=(0, 0, 0)):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.20 + .80*(1 - (1 - u)**2.2)); return {f'FxOnda{k}': dict(p=V(*c), g=giro(*g) @ giro(0, 30*u, 0), s=np.array([r, max(.05, alto*(1 - u*u)), r]))}
def marca(t, t0, t1, c, s=1.0, k=0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {f'FxMarca{k}': dict(p=V(*c), g=(0, 60*t, 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def franja(t, t0, t1, p, yaw=0.0, s=1.0, k=0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {f'FxMarcaL{k}': dict(p=V(*p), g=(0, yaw, 0), s=max(.002, s*u*(1 + .03*math.sin(t*20))))} if u > 0 else {}
def abanico(t, t0, t1, p=(0, 0, .1), s=1.0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {'FxMarcaC': dict(p=V(*p), s=max(.002, s*u*(1 + .03*math.sin(t*20))))} if u > 0 else {}
def chispas(t, t0, c, n=8, n0=0, fuerza=2.0, dura=.6, tam=1.0, sub=.9):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    def f(e):
        out = {}; q = np.asarray(recuerda(e, ('ch', t0, n0), t, t0, lambda: c(e)) if callable(c) else c, float)
        for i in range(n): a = TAU*i/n + .4*(i % 2); r = fuerza*dura*(1 - (1 - u)**2.2)*(.7 + .3*(i % 3))*.6; out[f'FxChispa{(n0 + i) % 12}'] = dict(p=q + V(math.sin(a)*r, sub*(.3 + .4*(i % 3))*(1 - (1 - u)**2) - .5*u*u, math.cos(a)*r), g=(0, 160*u, 40*i), s=tam*math.sin(math.pi*min(1, u + .12))**.6)
        return out
    return f
def saltan(pieza, total, t, t0, c, n=10, n0=0, fuerza=2.4, dura=.9, abre=1.0, tam=1.0, semi=0, g=8.0, dire=(0, 0, 0)):
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .3*math.sin(i*5.1); f = fuerza*(.70 + .6*((i*37 + semi*13) % 10)/10); v = V(math.sin(a)*abre*(.6 + .6*(i % 2)), f, math.cos(a)*abre*(.6 + .6*(i % 2))) + V(*dire); p = np.asarray(c, float) + v*u - V(0, .5*g*u*u, 0)
        if p[1] < .03: p[1] = .03
        out[f'{pieza}{(n0 + i) % total}'] = dict(p=p, g=(300*u + 60*i, 200*u, 90*i), s=tam*(.8 + .3*(i % 3))*lim((dura - u)*6)*lim(u*30 + .3))
    return out
def trozos(t, t0, c, n=12, n0=0, **k): return saltan('FxTrozo', 12, t, t0, c, n, n0, **k)
def puff(t, t0, c, n0=0, n=6, tam=1.0, abre=.35, dura=.6, alto=.14, semi=0): return polvo(t, t0, np.asarray(c, float), n0, n, abre, tam, dura, alto, semi)
def grieta(t, t0, t1, c, s=1.0): return {'FxGrieta': dict(p=V(*c) + V(0, .004, 0), s=s*lim((t - t0)*14 + .05)*lim((t1 - t)*3))} if t0 < t < t1 else {}
def sudor(t, a, b, n=2, c=(-.24, 1.36, .16)):
    def f(e):
        o = {}
        if a < t < b:
            for i in range(n): u = ((t - a)/.45 + i/n) % 1.0; g = (-1)**i; o[f'FxSudor{i}'] = dict(p=en_cab(e, (g*(abs(c[0]) + .16*u), c[1] - .30*u*u + .09*math.sin(math.pi*u), c[2])), g=(0, 0, -g*40), s=1.2*math.sin(math.pi*u))
        return o
    return f
def plumas(t, t0, c, n=5, n0=0, dura=1.5, abre=.5, sube_=.35, cae_=.55, tam=1.0, semi=0, dire=(0, 0, 0)):
    """Plumas sueltas: saltan y bajan meciéndose. c: punto o función del actor medida en t0."""
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    def f(e):
        o = {}; q = np.asarray(recuerda(e, ('pl', t0, n0), t, t0, lambda: c(e)) if callable(c) else c, float)
        for i in range(n):
            a = TAU*(i/n + .13*semi) + .5*math.sin(3*i); r = abre*(1 - (1 - u)**2.6)*(.6 + .5*((i*3) % 4)/3); m = math.sin(TAU*(1.6*u + i*.21)); p = q + V(math.sin(a)*r + .09*m, sube_*(1 - (1 - min(1, u*3))**2) - cae_*max(0, u - .18)**1.15*(1 + .2*(i % 3)), math.cos(a)*r*.8) + V(*dire)*(1 - (1 - u)**2); p[1] = max(.02, p[1])
            o[f'FxPluma{(n0 + i) % 14}'] = dict(p=p, g=(50*m + 30*i, 60*i + 90*u, 70*m + 24*i), s=max(.002, tam*lim(u*14)*lim((1 - u)*5)))
        return o
    return f
def gallis(t, a, b, c=(0, 1.62, .06), R=.30, vel=1.0, T=None, sale=True):
    """Tres gallinitas que le dan vueltas a la cabeza cuando está mareada."""
    w = pulso(t, a, a + .2, b - .2, b) if sale else 1.0
    if w <= .01: return {}
    def f(e):
        o = {}
        for i in range(3): q = TAU*(vel*t + i/3); d = V(math.sin(q), 0, math.cos(q)); o[f'FxGalli{i}'] = dict(p=(en_cab(e, c)) + d*R + V(0, .030*abs(math.sin(q*2.5 + i)), 0), g=(0, math.degrees(q) + 90, 10*math.sin(q*5)), s=max(.002, w*1.05))
        return o
    return f

# ---- rayos
def rayo(t, t0, c, k=0, s=1.0, dura=.30, desc=True, tam=1.0):
    """Cae del cielo: tres destellos (cambia de forma), el del golpe es el más grande."""
    u = t - t0
    if not -.034 <= u <= dura: return {}
    o = {}; i = int(max(0, u)*30); vivo = u < .10 or (i % 3 != 2 and u < dura*.75); f = (1.25 if u < .07 else 1.0 - .5*u/dura); c = V(*c)
    if vivo: o[f'FxRayo{(k + i//2) % 4}'] = dict(p=c, g=(0, 73*(i//2) + 40*k, 0), s=s*f)
    if desc and u >= 0: o[f'FxDescarga{k % 4}'] = dict(p=c + V(0, .16, 0), g=(0, 60*i, 0), s=max(.002, tam*(1.5 if u < .07 else 1.2)*lim((dura - u)/dura*1.4)))
    return o
def corre(t, t0, a, b, k=0, dura=.22, vel=14.0):
    """Rayo que corre por el suelo de a hasta b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = float(np.linalg.norm(d)); u = t - t0
    if not 0 <= u <= dura: return {}
    i = int(u*30); q = lim(u*vel/L + .15); return {f'FxRayoL{(k + i) % 3}': dict(p=a, g=lleva_a(d) @ rz(1.9*i), s=np.array([1, 1, 1])*max(.002, L*q)*lim((dura - u)*12))}
def descarga(t, t0, c, k=0, tam=1.0, dura=.26):
    u = t - t0
    if not 0 <= u <= dura: return {}
    i = int(u*30); return lambda e: {f'FxDescarga{k % 4}': dict(p=c(e) if callable(c) else V(*c), g=(37*i, 90*i, 0), s=max(.002, tam*(1.3 - .9*u/dura)*(1 if i % 3 != 2 else .55)))}
def carga(t, a, b, donde, k=0, tam=.5):
    """La electricidad de la punta de la lanza mientras se carga."""
    if not a < t < b: return {}
    i = int(t*30); return lambda e: {f'FxDescarga{k % 4}': dict(p=donde(e), g=(47*i, 80*i, 31*i), s=max(.002, tam*(.6 + .5*((i*7) % 5)/4)*lim((t - a)/(b - a)*1.4 + .2)*(1 if i % 4 != 3 else .3)))}
def soplo(t, t0, c, yaw=0.0, k=0, L=1.6, dura=.42, s0=.5, s1=1.7, y=0.0):
    """Media luna de aire que avanza y crece."""
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    d = V(math.sin(rad(yaw)), 0, math.cos(rad(yaw))); q = 1 - (1 - u)**1.6; return {f'FxViento{k % 6}': dict(p=V(*c) + d*L*q + V(0, y*q, 0), g=(0, yaw, 22*(-1)**k), s=max(.002, (s0 + (s1 - s0)*q)*lim(u*8)*lim((1 - u)*3)))}


# ------------------------------------------------------------------------------ reposos
def Idle(t, T=4.4):
    a = resp(t, T/2); s1 = seno(t, T); s2 = seno(t, T, .25); mx = K(t, (0, 0), (.7, -24), (1.7, -24), (2.3, 20), (3.4, 20), (4.0, 0), (4.4, 0)); b = parpadea(t, .75, 2.32, 3.9)
    return q_(respira=a, cad=(.010*s1, -.006 + .008*a, 0), cadg=(0, 4 + .5*s1, .9*s1), pecho=(-3 - 1.5*a, -4 + .16*mx, -1.2*s1), cab=(1 + 1.5*a, .72*mx, 2.0*s2), mira=(mx*.55, -2 + 3*s2), parp=(.22 + .78*b, .22 + .78*b), alitas=((2 + 3*a + 10*campana(t, 2.42, .12) + 8*campana(t, 2.66, .10), 3*a), (2 + 3*a, 3*a)), alas=CAPA_(a, s1), colaa=(2*s1, 0),
              lanza=mu((.485 + .004*s1, .645, .16), (.6*s2, 0, .7*s1)), escudo=mu((-.45 + .006*s1, .56 + .008*a, .10), (8, -52 + 1.5*s2, 0)), chisme=ch(t, T), ritmo=rit(T))
def Guardia(t, T=1.6):
    a = resp(t, T); s1 = seno(t, T); s2 = seno(t, T, .25)
    return g_(respira=a, cad=(.014*s1, -.050 - .013*a, 0), cadg=(3, -10, 1.2*s1), pecho=(7 + 1.5*a, 4 + 2.5*s1, -1.4*s1), cab=(-5 - 1.5*a, 6 - 2.5*s1, 1.2*s2), lanza=lz((.330 + .008*s1, .800 + .010*s2, .150), (-.10 + .02*s1, .10 + .03*s2, 1), (0, 1, -.1), 'pecho'), escudo=esc((-.250, .775 + .012*s2, .330 + .008*s1), (-.18, .04, 1), e='pecho'), alas=ala(.40 + .035*a, alza=16 + 3*s2, barre=6 + 2*s1, codo=6 + 3*a, muneca=-6 - 4*a), alitas=(10 + 3*s2, 8), chisme=ch(t, T, 'alerta'), ritmo=rit(T))
REPO = dict(Idle=(Idle, 4.4), Guardia=(Guardia, 1.6))

# ------------------------------------------------------------------------------ una acción sale de un reposo y vuelve a otro
def _mezc(a, b, w):
    o = {}
    for k in CH0:
        x, y = a.get(k, CH0[k]), b.get(k, CH0[k])
        if k == 'ojos': o[k] = x if w < .5 else y
        elif k == 'lugar': o[k] = x if y is None and x is None else [(q*(1 - w), l) for q, l in _lista(x or CASA)] + [(q*w, l) for q, l in _lista(y or CASA)]
        elif isinstance(x, (int, float)): o[k] = x*(1 - w) + y*w
        else: o[k] = tuple(np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w) if np.ndim(x) == 1 else tuple(map(tuple, np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w))
    return o
def _par(x): return (x, x) if isinstance(x, dict) else x
def _funde(a, b, w):
    """Mezcla dos posturas completas: w = 0 es a, w = 1 es b."""
    if w <= 0: return a
    if w >= 1: return b
    o = dict(a); ju = lambda x, y: [(q*(1 - w), h) for q, h in _lista(x)] + [(q*w, h) for q, h in _lista(y)]
    for k in BASE:
        x, y = a[k], b[k]
        if k == 'manos': o[k] = {l: ju(x[l], y[l]) for l in 'DI'}
        elif k in ('lanza', 'escudo'): o[k] = ju(x, y)
        elif k == 'pies': o[k] = {l: ({q: (x[l][q]*(1 - w) + y[l][q]*w if q != 'en' else x[l][q]) for q in x[l]} if x[l]['en'] == y[l]['en'] else (x[l] if w < .5 else y[l])) for l in 'DI'}
        elif k == 'alas': o[k] = tuple(mezcla(p, q, w) for p, q in zip(_par(x), _par(y)))
        elif k == 'chisme': o[k] = _mezc(x, y, w)
        elif k in ('cuerno', 'tinta'):
            if x is not None and y is not None: o[k] = ju(x, y)
            else: o[k] = x if w < .5 else y
        elif k in ('trz',): o[k] = x if y is None else y; o[k] = None if o[k] is None else _trz(o[k], (1 - w) if y is None else w)
        elif k in ('perg', 'fx', 'final', 'ritmo'): o[k] = x if w < .5 else y
        elif k in ('luz', 'luzl'): o[k] = x*(1 - w) + y*w
        elif isinstance(x, (int, float)): o[k] = x*(1 - w) + y*w
        else:
            f = lambda q: np.array((q, q) if k in ('alitas',) and np.isscalar(q[0]) else q, float); r = f(x)*(1 - w) + f(y)*w; o[k] = tuple(map(tuple, r)) if r.ndim > 1 else tuple(r)
    return o
def _trz(T, w): return (T[0], T[1]*w) if np.isscalar(T[1]) else tuple((d, f*w) for d, f in T)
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
CLIPS['Idle_loop'] = (Idle, 4.4, None); CLIPS['Guardia_loop'] = (Guardia, 1.6, None)

def pata(u, a, alto=.10, duty=.60, tal=22):
    """Un paso: u (0 a 1) da (z, y, talón). Pisa de +a a -a y vuelve por el aire."""
    u = u % 1.0
    if u < duty: q = u/duty; return a - 2*a*q, 0.0, tal*max(0, (q - .72)/.28)
    q = (u - duty)/(1 - duty); return -a + 2*a*suave(q), alto*math.sin(math.pi*q), tal*(1 - q)*(1 - q) - .8*tal*math.sin(math.pi*q)*q
def camino(t, *P, alto=.05):
    """Un pie que cambia de lugar levantándose solo: (segundo, pie(...))."""
    if t <= P[0][0]: return P[0][1]
    for a, b in zip(P, P[1:]):
        if t < b[0]:
            u = suave((t - a[0])/(b[0] - a[0])); q = {k: (a[1][k]*(1 - u) + b[1][k]*u if k != 'en' else a[1][k]) for k in a[1]}; d = math.hypot(b[1]['x'] - a[1]['x'], b[1]['z'] - a[1]['z']) + abs(b[1]['giro'] - a[1]['giro'])/300; q['y'] += min(1.0, d*9)*alto*4*u*(1 - u); return q
    return P[-1][1]


# ------------------------------------------------------------------------------ gracias
@clip('Lustra', 6.4, 'Idle')
def Lustra(t):
    """Le saca brillo al escudo con la cara hacia ella (y a ti te queda a la vista la gallina de tiza que alguien dibujó por dentro). Lo da vuelta, la ve... y Chisme se pone a silbar."""
    fr = pulso(t, .75, .95, 2.35, 2.55); w = TAU*2.3*t; giro_e = esc((-.120, .800, .400), (.10, .34, -1), e='pecho'); ver_ = esc((-.150, .830, .400), (.05, .10, 1), e='pecho'); bor = pulso(t, 4.55, 4.75, 5.55, 5.75); sust = pulso(t, 2.95, 3.05, 4.30, 4.5)
    E_ = mv(t, EI, (.20, .65, giro_e), (2.50, 2.88, ver_), (5.75, 6.15, EI)); L = mv(t, LI, (.05, .28, CLAVA), (5.80, 6.15, LI))
    friega = pa('D', (.060 + .070*math.cos(w), .830 + .065*math.sin(w), .335), (-.75, .55, .1), (0, -.1, 1), codo=(1.1, -.5, -.4)); cad_ = pa('D', (.300, .700, .180), (-.2, -.3, 1), (-1, 0, 0), codo=(1.3, 0, -.6)); alto_ = pa('D', (.330, .900, .260), (.2, 1, .1), (-.3, .1, 1), codo=(1.2, -.5, -.3)); raspa = pa('D', (.040 + .055*math.sin(TAU*5*t), .860 + .02*math.cos(TAU*5*t), .350), (-.7, .6, .1), (0, -.1, 1), codo=(1.1, -.5, -.4))
    D = mv(t, MI['D'], (.32, .75, friega), (2.35, 2.65, cad_), (2.95, 3.10, alto_), (4.35, 4.60, raspa), (5.55, 5.95, MI['D']))
    mir = K(t, (0, 0), (2.9, 0), (3.55, 0), (3.80, -38), (4.40, -38), (4.62, 0)); A = 'calma' if t < 2.4 else ('silba' if t < 5.6 else 'calma')
    return q_(respira=resp(t, 1.6), cad=(0, -.012*fr, 0), pecho=(1 + 4*fr + 3*bor, -4, 0), cab=(13*fr + 12*pulso(t, 2.7, 2.9, 3.55, 3.8) + 14*bor - 6*sust, -5*fr + .8*mir, 5*fr*math.sin(w*.5) - 6*pulso(t, 3.7, 3.9, 4.3, 4.5)), mira=(-4*fr + .6*mir, -14*fr - 12*pulso(t, 2.7, 2.9, 3.55, 3.75) - 14*bor), parp=(.30*fr + .06 + .6*parpadea(t, 1.9, 3.35) - .02*sust,)*2, ceno=(16 - 14*fr - 18*pulso(t, 2.95, 3.05, 3.6, 3.8) + 14*pulso(t, 3.75, 3.95, 5.6, 5.8),)*2,
              pup=1 - .34*pulso(t, 2.95, 3.05, 3.65, 3.85), cejas=((.012*sust*(t < 3.7) + .003*fr, 0),)*2, boca=12*pulso(t, 2.95, 3.02, 3.5, 3.7), bajo=(.4*pulso(t, 3.8, 4.0, 5.5, 5.7),)*2, alitas=(18*pulso(t, 2.95, 3.03, 3.5, 3.7) + 4*fr, 14*pulso(t, 2.95, 3.03, 3.5, 3.7)), manos=dict(D=D, I=toma('Escudo')), puno=(1 - .75*pulso(t, .35, .6, 5.6, 5.9), 1), lanza=L, escudo=E_, chisme=ch(t, 6.4, A),
              fx=junta(ting(t, 1.55, lambda e: e._en('escudo')[1]((.16, .16, .05)), .8, 0), ting(t, 2.05, lambda e: e._en('escudo')[1]((-.14, .10, .05)), .7, 1), puff(t, .26, (.5, .01, .15), 0, 3, .4, .14), notas(t, 3.35, 5.2, lambda e: en_pza(e, 'Chisme', (-.30, 1.30, .02)), 4, 1.1, (-.20, .40, .05), .75), sudor(t, 3.9, 5.4, 1)))

@clip('Cuento', 5.6, 'Idle')
def Cuento(t):
    """Chisme le cuenta al oído lo que dijo el Dragón Esmeralda (que no dijo nada). Se le van abriendo los ojos... «¿¡GALLINA!?»"""
    cu = pulso(t, .15, .45, 2.75, 2.9); ab = K(t, (.5, 0), (1.3, .15), (1.4, .55), (2.1, .6), (2.2, 1), (2.9, 1), (3.1, 0)); fu = pulso(t, 2.95, 3.12, 4.75, 5.15); tr = temb(t, 13)*fu; A = 'cuenta' if t < 2.85 else ('risa' if t > 3.35 else 'susto'); S = serie(3.10, 3, .20)
    al_ = lz((.440, 1.020, .180), (.12, 1, .22), (0, -.3, 1), 'mundo'); lan = mv(t, LI, (2.92, 3.14, al_), (4.70, 5.20, LI))
    return q_(respira=resp(t, 1.4)*(1 + 1.6*fu), cad=(-.010*cu, -.010*cu + .012*fu, 0), cadg=(0, 4, -1.5*cu), pecho=(-3 - 6*fu + .4*tr, -4 - 4*cu, 3*cu), cab=(3*cu - 12*fu + tr, -13*cu + 26*fu, 12*cu - 4*fu), mira=KV(t, (0, (0, 0)), (.5, (-30, 2)), (1.3, (-30, 2)), (1.45, (0, 0)), (2.05, (-6, 0)), (2.2, (0, 2)), (2.95, (0, 6)), (3.2, (22, 16)), (4.6, (22, 16)), (5.1, (0, 0))), parp=(.30 - .30*ab - .26*fu + .7*parpadea(t, 1.36, 2.12),)*2, abre=1 + .10*ab, pup=1 - .42*ab - .2*fu, ceno=(16 - 16*ab + 14*fu,)*2, cejas=((.014*ab - .004*fu, -6*ab + 14*fu),)*2, bajo=(.35*fu,)*2,
              boca=9*ab*(t < 2.95) + dice(t, *S, d=.19, amp=32) + 10*pulso(t, 3.7, 3.9, 4.6, 4.8), lengua=fu, alitas=(2 + 26*ab*(t < 3) + 30*fu + 3*tr, 16*ab + 18*fu), alas=ala(.22*fu + .015, alza=8*fu + 1.5*tr, codo=8*fu), lanza=lan, luzl=1.0 if 3.05 < t < 4.6 else 0.0, luz=fu, chisme=ch(t, 5.6, A),
              fx=junta(aviso(t, 2.18, (.0, 1.88, .02), .7, .9), plumas(t, 3.08, (0, 1.05, -.05), 6, 0, 1.6, .55, .45, 1.1), carga(t, 3.05, 4.5, lambda e: punta_(e), 0, .42), chispas(t, 3.08, lambda e: punta_(e), 6, 0, 1.0, .5, .7)))

PLISTA = lambda l=11.0, o=.10, c=None: dict(lugar=en('pecho', (-.080, .935, .400), (-16, 0, 0)), largo=l, piso=(-.25, 0, 1), cae=c if c is not None else V(0, -1, .10), onda=o)
@clip('Lista', 7.0, 'Idle')
def Lista(t):
    """Saca la lista de los no dignos: se desenrolla, llega al suelo y sigue rodando. Te mira de arriba abajo, busca tu renglón y te tacha."""
    lar = K(t, (.62, .6), (.85, 1.4), (1.05, 1.5), (1.75, 11, 'a'), (6.05, 11), (6.45, .4)); hay = .60 < t < 6.45; les = K(t, (1.9, 0), (2.2, 1), (2.9, 1), (3.1, 0), (4.35, 0), (4.6, 1), (5.75, 1), (6.0, 0)); mide = pulso(t, 3.05, 3.25, 4.25, 4.45); ta = pulso(t, 4.70, 4.80, 5.30, 5.40)
    P0 = en('pecho', (-.080, .935, .400), (-16, 0, 0)); I = mv(t, MI['I'], (.12, .30, toma('Escudo')), (.36, .62, pa('I', (-.150, .930, .360), (.6, .1, .8), (.1, .9, -.4), codo=(1.1, -.6, -.4))), (6.35, 6.65, MI['I']))
    es_ = mv(t, EI, (.08, .34, APOYA), (6.45, 6.85, EI)); L = mv(t, LI, (.05, .28, CLAVA), (6.40, 6.75, LI)); ray = K(t, (4.78, -.09), (4.98, .11, 'a'), (5.08, -.09), (5.26, .11, 'a')); plu = [(1.0, en('D', (.0, .035, .010), (-20, 0, -14)))]
    mol = pa('D', (.110, .940, .400), (-.55, .55, .45), (-.6, -.1, .8), codo=(1.1, -.6, -.4)); sac = pa('D', (.190, 1.330, .020), (-.3, .9, -.1), (-.8, 0, .3), 'cabeza', codo=(1.3, -.2, -.2)); ofr = pa('D', (.330, .900, .420), (.1, .2, 1), (0, 1, 0), codo=(1.2, -.5, -.5)); med = pa('D', (.250 + .02*math.sin(t*5), 1.02 - .20*mide*0 + K(t, (3.1, .08), (3.6, -.22), (4.1, .10)), .400), (-.1, .4, 1), (-1, .1, .1), codo=(1.1, -.5, -.5)); esc_ = pa('D', (.050 + ray*.8, .825, .395), (-.62, .42, .55), (-.6, -.5, .6), codo=(1.1, -.6, -.4))
    D = mv(t, MI['D'], (.30, .55, mol), (1.05, 1.45, sac), (1.62, 2.00, ofr), (2.95, 3.20, med), (4.35, 4.70, esc_), (5.45, 5.75, ofr), (6.05, 6.45, MI['D']))
    return q_(respira=resp(t, 2.3), pecho=(-1 + 5*les, -4, 0), cad=(0, -.012*mide, .02*mide), cab=(2 + 17*les - 4*mide + 10*K(t, (3.1, 0), (3.6, 1), (4.1, -.3), (4.3, 0)), 8*les*math.sin(TAU*1.1*t)*.6, 3 - 9*mide), mira=(K(t, (1.9, 0), (2.1, -12), (2.35, 12), (2.45, -12), (2.7, 12), (2.9, 0), (4.4, 0), (4.8, -8), (5.3, 8), (5.5, 0)), -12*les + K(t, (3.1, 0), (3.3, 12), (3.75, -20), (4.15, 6), (4.3, 0))), parp=(.24 + .20*les + .14*mide + .5*parpadea(t, 3.0, 5.6), .24 + .20*les - .14*mide + .5*parpadea(t, 3.0, 5.6)), ceno=(10 - 6*mide, 10 + 6*mide), cejas=((.002 - .008*mide, 4), (.002 + .016*mide, -8*mide)), boca=dice(t, *serie(5.42, 3, .17), d=.16, amp=20), lengua=.8*ta,
              manos=dict(D=D, I=I), puno=(1 - .5*pulso(t, .4, .6, 1.0, 1.2), .85), lanza=L, escudo=es_, tinta=plu if 1.40 < t < 6.15 else None, perg=dict(PLISTA(lar, .10*lim((lar - 2)/3)), lugar=dict(P0, s=lim((t - .58)*8)*lim((6.48 - t)*8) + .002)) if hay else None, chisme=ch(t, 7, 'apunta' if 2.1 < t < 4.3 else ('fiesta' if 4.9 < t < 6 else 'calma')), alitas=(4 + 8*ta, 4),
              fx=junta(puff(t, 1.62, (-.16, .02, .55), 0, 4, .5, .2), puff(t, .26, (.5, .01, .15), 8, 3, .4, .14), ting(t, 5.0, lambda e: e._en('Tinta')[1]((0, -.03, .02)), .55, 0), ting(t, 5.28, lambda e: e._en('Tinta')[1]((0, -.03, .02)), .75, 1)))

@clip('Canto', 6.6, 'Idle')
def Canto(t):
    """«¡Ho-jo-to-hóoo!» Abre las alas, la lanza al cielo y le contesta un trueno. Y después el eco de la montaña: «co... co... coó»."""
    S = [1.00, 1.24, 1.48, 1.80]; can = max([math.sin(math.pi*lim((t - s)/d))**.45 for s, d in zip(S, (.20, .20, .24, 1.05))]); ab = K(t, (.35, 0), (1.05, 1, 'r'), (2.95, 1), (3.35, .55), (3.9, .5), (5.6, 0)); oi = pulso(t, 3.25, 3.45, 5.7, 6.0); inhala = pulso(t, .30, .75, .95, 1.05); EC = [3.55, 3.95, 4.40]; dig = pulso(t, 4.70, 4.85, 5.75, 6.05)
    arr = lz((.440, 1.150, .100), (.16, 1, .06), (0, 0, 1), 'mundo'); lan = mv(t, LI, (.45, .95, arr), (3.10, 3.70, LI)); ea = esc((-.480, .860, .120), (-.55, .20, .9), e='mundo'); es_ = mv(t, EI, (.45, 1.0, ea), (3.10, 3.70, EI)); vib = math.sin(TAU*5.6*t)*pulso(t, 2.0, 2.2, 2.7, 2.85)
    return q_(respira=1.8*inhala + 1.0*can, cad=(0, .022*ab*(t < 3), 0), cadg=(0, 4*(1 - ab), 0), pecho=(-3 - 9*inhala - 8*ab*(t < 3.2), -4*(1 - ab), 0), cab=(2 - 16*pulso(t, .5, 1.0, 2.9, 3.2) + 1.6*vib, -24*pulso(t, 3.45, 3.6, 4.0, 4.1) + 24*pulso(t, 4.0, 4.15, 4.6, 4.7), 7*oi*(t < 4.7)), mira=(-26*pulso(t, 3.35, 3.5, 3.9, 4.0) + 26*pulso(t, 3.9, 4.05, 4.6, 4.7) - 34*dig, 12*pulso(t, .5, 1, 2.9, 3.2)), parp=(.22 + .74*pulso(t, 1.75, 1.9, 2.65, 2.9) - .18*pulso(t, 3.4, 3.5, 4.6, 4.7) + .22*dig,)*2, ceno=(16 - 14*pulso(t, .5, .9, 3.0, 3.3) - 14*pulso(t, 3.4, 3.5, 4.6, 4.7) + 8*dig,)*2, cejas=((.010*pulso(t, 3.4, 3.5, 4.6, 4.7) + .008*pulso(t, 1.7, 1.9, 2.7, 2.9), -5*pulso(t, 1.7, 1.9, 2.7, 2.9) + 8*dig),)*2,
              boca=34*can, lengua=can, alas=ala(ab, alza=16*ab + 3*vib, codo=4*ab, muneca=5*ab), alitas=(4 + 20*ab + 14*campana(t, EC[0] + .05, .12) + 14*campana(t, EC[1] + .05, .12) + 18*campana(t, EC[2] + .05, .16) - 24*dig, 10*ab), luz=lim(ab*1.4)*(t < 3.3), luzl=1.0 if 1.0 < t < 3.1 else 0.0, lanza=lan, escudo=es_, chisme=ch(t, 6.6, 'tapa' if t < 3.0 else 'risa'),
              fx=junta(notas(t, 1.0, 2.7, lambda e: en_cab(e, (.05, 1.20, .46)), 5, 1.2, (.30, .62, .30), .9), rayo(t, 1.80, (-.95, 0, -1.15), 0, .85, .34, tam=.8), rayo(t, 2.36, (1.05, 0, -1.25), 1, .85, .34, tam=.8), carga(t, 1.0, 3.0, lambda e: punta_(e), 2, .5), plumas(t, 1.06, (0, 1.0, -.2), 5, 0, 1.7, .8, .35, 1.0), sudor(t, 4.75, 5.7, 1)))

@clip('Duerme_loop', 4.4)
def Duerme(t):
    """Duerme parada en una pata, abrazada a la lanza, tapada con un ala. Las alitas del casco siguen de guardia."""
    T = 4.4; a = resp(t, T/2); s1 = seno(t, T); tw = campana(t, 1.5, .10) + campana(t, 1.72, .10)
    return q_(respira=1.7*a, raiz=(0, 0, 0), cad=(.050, -.030 - .010*a, .01), cadg=(4, 8, -4 + .8*s1), pecho=(9 + 2*a, 10, 6 - .8*s1), cab=(24 + 4*a, 16, -12), parp=(1, 1), bajo=(.3, .3), ceno=(0, 0), cejas=((.004, -8), (.004, -8)), boca=6*a, alitas=((-34 + 26*tw, 0), (-30, -4)), pies=dict(D=pie(.0, 0, .0, 0, 10), I=pie(.045, .190, .085, 34, -8)),
              lanza=mu((.300, .640, .285), (-4, 0, 4)), manos=dict(D=toma('Lanza', .06, codo=(1.2, -.4, -.3)), I=toma('Lanza', .20, codo=(1.2, -.5, -.2))), escudo=esc((-.330, .285, .230), (-.40, .32, .85)), alas=(ala(.02*a), ala(.10, alza=-6, barre=-30 - 2*a)), chisme=ch(t, T, 'duerme'), fx=zetas(t, T/2, (.14, 1.52, .24)), ritmo=rit(T))


# ------------------------------------------------------------------------------ marchas
T_CAM, A_CAM = 1.05, .135; T_CRR, A_CRR = .56, .200; T_ACE, A_ACE = 1.1, .095; T_RTR, A_RTR = 1.0, .080
AVANCE = dict(Caminar_loop=2*A_CAM/(.60*T_CAM), Acecha_loop=2*A_ACE/(.62*T_ACE), Correr_loop=2*A_CRR/(.40*T_CRR), Retrocede_loop=-2*A_RTR/(.62*T_RTR), Volar_loop=3.4/1.7)
@clip('Caminar_loop', T_CAM)
def Caminar(t):
    """Desfile de una sola persona: paso solemne, la lanza de bastón y Chisme abanderada."""
    u = t/T_CAM; zD, yD, tD = pata(u, A_CAM, .085, .60, 24); zI, yI, tI = pata(u + .5, A_CAM, .085, .60, 24); c = math.cos(TAU*u); s = math.sin(TAU*(u + .06)); d = abs(math.sin(TAU*(u - .04))); zl = .14 + .10*c; yl = .645 + .075*max(0.0, math.sin(TAU*(u + .02)))
    return q_(raiz=(.020*s, -.022 + .020*d, 0), cadg=(2, -7*c, 2.6*s), pecho=(-4, 7*c, -3.0*s), cab=(1 + 1.5*d, -3*c, 1.4*s), pies=dict(D=pie(.0, yD, zD, tD, 8), I=pie(.0, yI, zI, tI, -8)), lanza=mu((.480, yl, zl), (10*c - 3, 0, 1*s)), escudo=mu((-.445, .575 + .012*d, .06 - .055*c), (8, -58 + 4*c, 0)), alas=(ala(.03 + .02*d, barre=2.5*c), ala(.03 + .02*d, barre=-2.5*c)), alitas=(4 + 6*d, 4 + 4*d), viento=(0, 0, -.55), parp=(.24 + .7*parpadea(t, .55),)*2, colaa=(3*d, 0),
              chisme=ch(t, T_CAM, 'calma', giro=(0, 8, 0), cab=(-10, 6*c, 4*s), brazos=((130, 12 + 6*s), (24 + 20*c, 8)), salta=.012*d), fx=junta(puff(t, .02, (.14, .01, .12), 0, 2, .28, .08, .35, .04), puff(t, T_CAM/2 + .02, (-.14, .01, .12), 2, 2, .28, .08, .35, .04)), ritmo=rit(T_CAM))
@clip('Correr_loop', T_CRR)
def Correr(t):
    """A la carga: la lanza baja, el escudo adelante, las alas empujando y media carrera por el aire."""
    u = t/T_CRR; zD, yD, tD = pata(u, A_CRR, .17, .40, 40); zI, yI, tI = pata(u + .5, A_CRR, .17, .40, 40); c = math.cos(TAU*u); s = math.sin(TAU*(u + .06)); d = abs(math.sin(TAU*(u + .12)))
    return g_(raiz=(0, .010 + .045*d, 0), cad=(0, -.03, 0), cadg=(9, -9*c, 2*s), pecho=(18, 9*c, -2.5*s), cab=(-23 - 2*d, -4*c, 1.5*s), pies=dict(D=pie(-.02, yD, zD - .04, tD, 4), I=pie(.02, yI, zI - .04, tI, -4)), lanza=lz((.330, .790 + .012*d, .130 - .03*c), (-.12, .20 + .03*s, 1), (0, 1, -.1), 'pecho'), escudo=esc((-.255, .790, .320 + .02*c), (-.25, .10, 1), e='pecho'), alas=bate(TAU*u*2 + .6, 11, .74, 18, 20, .12), alitas=(16 + 5*s, 10), boca=8 + 5*d, viento=(0, 0, -2.4), colaa=(14, .10), chisme=ch(t, T_CRR, 'agarra', giro=(16, 0, 4*s)), fx=junta(puff(t, .02, (.12, .01, .12), 0, 3, .45, .16, .36), puff(t, T_CRR/2 + .02, (-.12, .01, .12), 3, 3, .45, .16, .36)), ritmo=rit(T_CRR))
@clip('Acecha_loop', T_ACE)
def Acecha(t):
    """Avanza en guardia, detrás del escudo, sin sacarte los ojos de encima."""
    u = t/T_ACE; zD, yD, tD = pata(u, A_ACE, .045, .62, 16); zI, yI, tI = pata(u + .5, A_ACE, .045, .62, 16); s = math.sin(TAU*(u + .08)); c = math.cos(TAU*u); a = resp(t, T_ACE/2)
    return g_(raiz=(.014*s, -.045 + .010*abs(s), 0), cadg=(6, -8 - 3*c, 1.6*s), pecho=(12, 4 + 4*c, -1.6*s), cab=(-13, 5 - 2*c, 1*s), pies=dict(D=pie(.045, yD, -.075 + zD, tD, 30), I=pie(-.030, yI, .085 + zI, tI, -8)), escudo=esc((-.215, .800 + .008*s, .350), (-.10, .04, 1), e='pecho'), lanza=lz((.330, .820 + .008*s, .110 + .012*c), (-.12, .12, 1), (0, 1, -.1), 'pecho'), alas=ala(.30 + .04*a, alza=10 + 3*s, barre=8, codo=6), viento=(0, 0, -.3), chisme=ch(t, T_ACE, 'alerta'), ritmo=rit(T_ACE))
@clip('Retrocede_loop', T_RTR)
def Retrocede(t):
    u = 1 - t/T_RTR; zD, yD, tD = pata(u, A_RTR, .045, .62, 12); zI, yI, tI = pata(u + .5, A_RTR, .045, .62, 12); s = math.sin(TAU*(u + .08)); a = resp(t, T_RTR/2)
    return g_(raiz=(.014*s, -.035, 0), cadg=(0, -8, 1.6*s), pecho=(2, 4, -1.6*s), cab=(-1, 5, 1*s), pies=dict(D=pie(.045, yD, -.075 + zD, tD, 30), I=pie(-.030, yI, .085 + zI, tI, -8)), escudo=esc((-.205, .830 + .008*s, .350), (-.08, .04, 1), e='pecho'), alas=ala(.45 + .05*a, alza=20 + 4*s, barre=2, codo=8), viento=(0, 0, .4), chisme=ch(t, T_RTR, 'agarra'), ritmo=rit(T_RTR))

ALTO_V = .62; T_VOL = .90
PV = lambda s=0.0, k=0.0: dict(D=pie(-.02, .075 + .03*k, -.055 + .02*s, 46, 6, en='cuerpo'), I=pie(.02, .115 - .03*k, -.02 - .02*s, 40, -6, en='cuerpo'))          # las patas recogidas en vuelo
def vuela_(t, T=T_VOL, amp=32, **k):
    ph = TAU*t/T; s = math.sin(ph); v = math.cos(ph); return g_(**{**dict(raiz=(0, ALTO_V - .055*math.sin(ph - .5), 0), girar=(14, 0, 0), eje=(0, .8, 0), cad=(0, 0, 0), cadg=(8, 0, 0), pecho=(4 + 2*v, 0, 0), cab=(-20 - 2*v, 0, 0), pies=PV(s, v), lanza=lz((.330, .810, .150), (-.10, -.10 + .03*s, 1), (0, 1, -.1), 'pecho'), escudo=esc((-.260, .790, .320), (-.22, .0, 1), e='pecho'), alas=bate(ph, amp), alitas=(10 - 14*v, 10), colaa=(-6*v + 6, .30), viento=(0, -.6*v, -.8), chisme=ch(t, T, 'agarra'), ritmo=rit(T)), **k})
@clip('Volar_loop', T_VOL)
def Volar(t): return vuela_(t)
@clip('Despegar', 1.25, 'Guardia', None)
def Despegar(t):
    """Se agacha, un aletazo que levanta el polvo y arriba."""
    ag = pulso(t, .10, .38, .42, .54); y = K(t, (.42, 0), (.75, .74, 'd'), (1.25, ALTO_V - .055*math.sin(-.5)))*1.0; ph = K(t, (.10, -.3), (.40, math.pi/2), (.62, math.pi*1.5, 'a'), (.80, TAU + .4), (1.02, TAU + math.pi*1.4), (1.25, 2*TAU)); w = sube(t, .42, .72); P = {l: ({q: PG[l][q]*(1 - w) + PV()[l][q]*w for q in ('x', 'y', 'z', 'talon', 'giro', 'ladeo')} | dict(en='cuerpo')) if t > .42 else PG[l] for l in 'DI'}
    V_ = vuela_(0.0); p = g_(cad=(0, -.05 - .13*ag, 0), cadg=(3 + 10*ag, -10*(1 - w), 0), pecho=(7 + 14*ag, 4*(1 - w), 0), cab=(-5 - 16*ag + 4*w, 6*(1 - w), 0), pies=P); q = _funde(p, dict(V_, pies=P), w); q.update(raiz=(0, y, 0), alas=bate(ph, 40, K(t, (.05, .4), (.36, 1)), 8), chisme=ch(t, 1.25, 'agarra'), viento=(0, -2.0*math.cos(ph), 0), boca=16*pulso(t, .4, .48, .7, .9), fx=junta(puff(t, .50, (0, .02, 0), 0, 12, 1.1, .95, .8, .2), onda(t, .52, (0, 0, 0), 1.25, .5, .7, 0), plumas(t, .54, (0, .8, -.1), 5, 0, 1.2*.55, .7, .2, .5))); return q
@clip('Aterrizar', 1.05, None, None)
def _nada(t): return Volar(t % T_VOL)
def Aterrizar(t):
    TC = .46; y = K(t, (0, ALTO_V - .055*math.sin(-.5)), (TC, 0, 'a')); w = sube(t, .10, TC); cai = K(t, (TC, 0), (TC + .07, 1, 'd'), (TC + .42, 0)); P = {l: ({q: PV()[l][q]*(1 - w) + PG[l][q]*w for q in ('x', 'y', 'z', 'talon', 'giro', 'ladeo')} | dict(en='cuerpo' if t < TC else 'mundo')) for l in 'DI'}; V_ = vuela_(0.0); G = Guardia((t - 1.05) % 1.6)
    q = _funde(dict(V_, pies=P), dict(G, pies=P), w); q.update(raiz=(0, y, 0), cad=(0, -.05*w - .12*cai, 0), pecho=(7*w + 12*cai, 4*w, 0), cab=su(q['cab'], (-10*cai, 0, 0)), alas=mezcla(ala(1, alza=26 + 14*math.sin(t*9), comba=8), _par(G['alas'])[0], sube(t, TC + .05, 1.02)), chisme=ch(t, 1.05, 'agarra') if t < .8 else G['chisme'], viento=(0, 1.6*(t < TC), 0), fx=junta(puff(t, TC, (0, .02, 0), 0, 10, .95, .7, .5, .16), onda(t, TC, (0, 0, 0), .9, .45, .7, 0))); return q
def _cierra(f, sale, T0, llega, T): f.previo = (sale, T0); f.vuelve = REPO[llega]; f.T = T; return f
CLIPS['Aterrizar'] = (_cierra(Aterrizar, Volar, T_VOL, 'Guardia', 1.05), 1.05, 'Volar')
CLIPS['Despegar'][0].vuelve = (Volar, T_VOL)


# ------------------------------------------------------------------------------ te vio, se calma, se burla, celebra
def alto(p, d=(0, 1, 0), z=(0, 0, 1)): return lz(p, d, z, 'mundo')
@clip('Te_vio', 2.9, 'Idle', 'Guardia', b=.34)
def Te_vio(t):
    """Chisme te apunta con el dedo. «¿Eres digno?» Un golpe de lanza en la roca, un trueno y las alas de par en par."""
    S = serie(.62, 4, .17); TG = 1.60; sl = K(t, (1.10, 0), (1.42, 1), (TG, -.06, 'a'), (TG + .25, 0)); ab = K(t, (TG - .02, 0), (TG + .20, 1, 'r'), (2.35, .95), (2.75, .40)); mi_ = sube(t, .30, .42); g = sube(t, 2.25, 2.75); lv = pulso(t, 1.12, 1.40, 1.48, TG)
    lan = mv(t, mu((.485, .645 + .26*sl, .16 + .05*sl), (-6*sl, 0, 3*sl)), (2.12, 2.60, LG)); es_ = mv(t, EI, (2.10, 2.60, EG))
    return _funde(q_(respira=resp(t, 1.8) + .8*lv, cad=(0, .016*lv - .035*campana(t, TG + .05, .16), 0), pecho=(-3 - 6*lv + 8*campana(t, TG + .06, .18) - 5*ab, -4*(1 - mi_), 0), cab=(2 - 4*mi_ - 4*ab, K(t, (0, -18), (.30, -18), (.42, 0, 'd')), 5*pulso(t, .5, .7, 1.2, 1.4)), cabp=(0, 0, .012*mi_), mira=(K(t, (0, -14), (.24, -14), (.34, 0)), 0), parp=(.30 - .10*mi_ - .08*ab, .30 - .22*mi_ + .10*pulso(t, .5, .7, 1.2, 1.4)), ceno=(16 + 8*ab, 16 + 8*ab), cejas=((-.002, 6), (.016*pulso(t, .5, .7, 1.2, 1.4), -8*pulso(t, .5, .7, 1.2, 1.4))), boca=dice(t, *S, d=.16, amp=20) + 20*pulso(t, TG, TG + .06, TG + .4, TG + .6),
                     alitas=(4 + 22*campana(t, .40, .16) + 22*ab, 14*ab), alas=ala(ab, alza=18*ab, codo=5*ab, muneca=5*ab), luz=lim(ab*1.3), luzl=1.0 if TG - .05 < t < 2.5 else 0.0, lanza=lan, escudo=es_, chisme=ch(t, 2.9, 'apunta' if t < 1.4 else ('agarra' if t < 2.0 else 'alerta')),
                     fx=junta(onda(t, TG, (.48, .0, .16), 1.5, .55, 1.0, 1), puff(t, TG, (.48, .02, .16), 0, 10, .8, .6), *[corre(t, TG + .02*i, (.48, 0, .16), (.48 + 1.3*math.sin(a), 0, .16 + 1.3*math.cos(a)), i, .24) for i, a in enumerate((.5, 2.4, 4.4))], rayo(t, TG, (-.75, 0, -1.0), 0, .9, .32, tam=.9), rayo(t, TG + .10, (1.0, 0, -1.1), 1, .9, .32, tam=.9), plumas(t, TG + .03, (0, 1.0, -.15), 6, 0, 1.05, .9, .4, .6), trozos(t, TG, (.48, .02, .16), 6, 0, tam=.45, fuerza=1.6, abre=.6, dura=.6))), Guardia((t - 2.9) % 1.6), g*0)

@clip('Se_calma', 1.9, 'Guardia', 'Idle', b=.40)
def Se_calma(t):
    """Baja la lanza, pliega las alas y suspira. Chisme quería más pelea."""
    w = sube(t, .15, 1.0); G, I = Guardia(t % 1.6), Idle((t - 1.9) % 4.4); p = _funde(G, I, w); s_ = pulso(t, .55, .80, 1.05, 1.35); p.update(respira=1.6*pulso(t, .35, .6, .7, 1.0), pecho=su(p['pecho'], (-5*pulso(t, .35, .6, .7, .9) + 5*s_, 0, 0)), cab=su(p['cab'], (-6*pulso(t, .35, .6, .7, .9) + 8*s_, 0, 0)), boca=11*s_, parp=(.25 + .5*s_,)*2, alitas=(10*(1 - w) - 16*s_, 6*(1 - w)), chisme=ch(t, 1.9, 'calma', brazos=((20, 30 + 30*s_), (20, 30 + 30*s_)), cab=(20*s_, 0, 0)))
    P0, P1 = PG, PI; p['pies'] = dict(D=camino(t, (.25, P0['D']), (.60, P1['D'])), I=camino(t, (.60, P0['I']), (.95, P1['I']))); return p

@clip('Burla', 3.8, 'Guardia')
def Burla(t):
    """«¡NO DIGNO!», con el pulgar para abajo. A su espalda, Chisme imita a una gallina. Se da vuelta... y la ardilla está silbando."""
    S = [.78, 1.10, 1.30]; pu = K(t, (.35, 0), (.62, 1), (.76, 1), (.92, -1, 'r'), (2.0, -1), (2.35, 0)); vira = pulso(t, 2.05, 2.25, 2.95, 3.2); hen = pulso(t, 1.45, 1.6, 2.05, 2.12); al_ = math.sin(TAU*4.2*t); w = pulso(t, .12, .40, 3.15, 3.55)
    A = K(t, (.35, 0), (.62, 0), (.76, 0), (.92, 180, 'r'), (2.0, 180), (2.35, 0)); R0 = palma(1, (-.85, 0, .52), (-.52, 0, -.85)); ma = lambda a: mano(tuple(V(.330, 1.020 - .170*a/180, .455)), 'pecho', ejg(uni(V(-.85, 0, .52)), a) @ R0, codo=(1.1, -.4 + .5*a/180, -.5))
    D = mv(t, QG['manos']['D'], (.15, .55, ma(A)), (2.95, 3.40, QG['manos']['D'])); L = mv(t, LG, (.05, .30, CLAVA), (3.20, 3.60, LG)); E_ = mv(t, EG, (.10, .45, EI), (3.10, 3.50, EG))
    CH = ch(t, 3.8, 'risa') if t < 1.42 else (ch(t, 3.8, 'fiesta', salta=.02*abs(al_), brazos=((30, 62 + 34*al_), (30, 62 + 34*al_)), cab=(-14 + 20*max(0, math.sin(TAU*3*t)), 30, 0), ojos='abre', boca=.4 + .6*abs(al_)) if t < 2.12 else ch(t, 3.8, 'silba' if t < 3.2 else 'calma'))
    return g_(respira=resp(t, 1.9), cad=(0, -.050 + .035*w, 0), cadg=(3 - 3*w, -10 + 10*w, 0), pecho=(7 - 12*w, 4 - 2*w, 0), cab=(-5 + 1*w - 4*vira, 6 - 6*w - 46*vira, 4*w*(1 - vira) + 9*vira), mira=(-30*vira, -8*(pu < 0)*(1 - vira)), parp=(.20 + .20*w - .12*vira, .20 + .20*w - .12*vira), ceno=(26 - 8*w,)*2, bajo=(.25*(1 - w) + .3*vira,)*2, cejas=((.004*w, 4), (.018*w*(1 - vira), -6*w*(1 - vira))), boca=dice(t, *S, d=.20, amp=26), manos=dict(D=D, I=toma('Escudo')), puno=(1.0, 1), pulgar=(pulso(t, .40, .60, 2.95, 3.2), 0), lanza=L, escudo=E_, alas=ala(.40 - .34*w, alza=16 - 14*w, barre=6, codo=6*(1 - w), muneca=-6*(1 - w)), alitas=(10 - 4*w + 20*campana(t, 2.12, .14), 8), chisme=CH,
              fx=junta(notas(t, 2.25, 3.2, lambda e: en_pza(e, 'Chisme', (-.30, 1.30, .02)), 3, .9, (-.20, .36, .05), .7), puff(t, .92, (.36, .72, .42), 0, 2, .25, .06, .3), ting(t, .64, lambda e: e._en('D')[1]((0, .04, .06)), .7, 0)))
def ejg(e, a): return eje_giro(uni(np.asarray(e, float)), rad(a))
@clip('Celebra', 6.4, 'Guardia', 'Idle', b=.36)
def Celebra(t):
    """Fanfarria de victoria en el cuerno de guerra: gloriosa, larguísima... y a la última nota el cuerno pone un huevo. Lo esconde con el ala. Nadie vio nada."""
    S = [1.00, 1.30, 1.60, 1.90, 2.20]; so = max([math.sin(math.pi*lim((t - s)/d))**.4 for s, d in zip(S, (.24, .24, .24, .24, .85))]); bo = pulso(t, .45, .85, 3.15, 3.45); HU = 3.10; mir = pulso(t, 3.45, 3.62, 4.05, 4.2); w = sube(t, .05, .5); lados = K(t, (4.35, 0), (4.50, -34), (4.72, -34), (4.92, 34), (5.14, 34), (5.35, 0)); tapa = pulso(t, 4.95, 5.25, 5.75, 6.1); ab = K(t, (.5, .2), (1.0, .9), (3.0, .95), (3.3, .35), (4.4, .1), (6.0, 0))
    CB = V(0, 1.105, .470); cb = lambda p, g: lugar('cabeza', tuple(p), g); Rb = giro(-24 - 5*so, 0, 0); cu_ = lugar('cabeza', tuple(CB - Rb @ V(0, .005, -.12)), Rb)          # la boquilla en la punta del pico
    miro = lugar('pecho', (-.120, .960, .400), giro(-52 + 0*t, 168, 0)); cint = lugar('cadera', (-.196, .600, .060), giro(28, 172, 0)); CU = None if t < .34 or t > 5.55 else mv(t, cint, (.40, .80, cu_), (3.18, 3.50, miro), (5.05, 5.50, cint))
    ag = lambda h=.02: dict(mano((-.036, .015, -.050), 'cuerno', palma(-1, (.35, .1, .9), (.9, .1, -.35)), codo=(1.2, -.3, -.4)))
    I = mv(t, toma('Escudo'), (.16, .34, pa('I', (-.250, .620, .120), (.2, -.5, .8), (.8, 0, -.2), codo=(1.3, .2, -.6))), (.36, .50, ag()), (5.45, 5.70, pa('I', (-.330, .560, .150), (0, -.5, .6), (.8, 0, -.2), codo=(1.3, .2, -.6))), (5.75, 6.05, toma('Escudo'))); es_ = mv(t, EG, (.05, .34, APOYA), (5.80, 6.20, EI)); LA = alto((.440, 1.120 + .02*so, .110), (.18, 1, .04)); L = mv(t, LG, (.10, .55, LA), (3.20, 3.80, LI))
    PH = V(-.02, .150, .620); u = t - HU
    def huevo(e):
        if t < HU: return {}
        b = np.asarray(recuerda(e, 'hv', t, HU, lambda: e._en('cuerno')[1](e.m.cuerno_p)), float); v = V((PH[0] - b[0])/.62, 1.2, (PH[2] - b[2])/.62); x, y = 0, 0; q = min(u, .62); p = b + v*q - V(0, .5*9*q*q, 0); p[1] = max(.085, p[1]) if u < .62 else .085 + .10*abs(math.sin(math.pi*(u - .62)/.24))*lim((1.1 - u)*3); s = .58*lim(u*14 + .2)*lim((5.95 - t)*8); return {'FxHuevo': dict(p=p, g=(0, 0, 14*math.sin(9*u)*lim((2.0 - u))*(u > .62)), s=max(.002, s))}
    return _funde(Guardia(t % 1.6), q_(respira=1.6*pulso(t, .7, .95, 1.0, 1.2) + so, pies=dict(D=camino(t, (.1, PG['D']), (.45, PI['D'])), I=camino(t, (.45, PG['I']), (.8, PI['I']))), pecho=(-3 - 7*bo + 6*mir + 6*tapa, -4, 0), cad=(0, -.02*tapa, 0), cab=(2 - 17*bo + 15*mir + 6*pulso(t, 4.1, 4.25, 4.4, 4.5) - 3*(lados != 0), -14*mir + .9*lados, 6*mir), mira=(.8*lados - 10*mir, -12*mir - 24*pulso(t, 4.10, 4.2, 4.34, 4.4) - 18*tapa), parp=(.22 + .60*bo*(t > .9) - .20*mir - .20*(lados != 0),)*2, ceno=(16 - 12*bo - 16*pulso(t, 3.5, 3.6, 5.2, 5.4),)*2, cejas=((.010*bo + .014*mir + .010*(lados != 0), -6*(lados != 0)),)*2, pup=1 - .35*pulso(t, 3.5, 3.6, 5.2, 5.4), boca=5*bo + 13*mir, abre=1 + .08*mir,
              alas=(ala(ab, alza=14*ab), mezcla(ala(ab, alza=14*ab), ala(.55, alza=-26, barre=-52, incl=-14), tapa)), alitas=(6 + 14*so + 14*campana(t, HU + .05, .14) - 16*mir, 8*bo), lanza=L, escudo=es_, manos=dict(D=toma('Lanza', .0), I=I), puno=(1, .85), cuerno=CU, luz=bo, luzl=1.0 if .8 < t < 3.0 else 0.0, chisme=ch(t, 6.4, 'fiesta' if t < 3.1 else ('susto' if t < 3.5 else 'risa'))), w) | dict(
              fx=junta(huevo, *[onda_cuerno(t, s, i) for i, s in enumerate(S + [2.5, 2.75])], notas(t, 1.0, 2.95, lambda e: e._en('cuerno')[1](e.m.cuerno_p), 6, 1.2, (.05, .60, .60), .85), rayo(t, 2.24, (-.95, 0, -1.1), 0, .9, .32, tam=.8), rayo(t, 2.62, (1.05, 0, -1.2), 1, .9, .32, tam=.8), carga(t, .9, 2.95, lambda e: punta_(e), 2, .45), puff(t, HU, (0, 1.1, .75), 0, 4, .35, .12), plumas(t, HU, lambda e: e._en('cuerno')[1](e.m.cuerno_p), 3, 0, 1.4, .22, .25, .8), sudor(t, 4.3, 5.4, 1)))
def suena(t, t0, c, d, k=0, L=.85, dura=.42, s0=.22, s1=1.0):
    """Aro de sonido que sale de c hacia d y crece."""
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    q = 1 - (1 - u)**1.5; return {f'FxSon{k}': dict(p=np.asarray(c, float) + uni(np.asarray(d, float))*L*q, g=lleva_a(d), s=max(.002, (s0 + (s1 - s0)*q)*lim(u*9 + .1)*lim((1 - u)*3)))}
def onda_cuerno(t, t0, k):
    return lambda e: suena(t, t0, e._en('cuerno')[1](e.m.cuerno_p), e._en('cuerno')[0] @ V(0, -.1, 1), k % 6)

# ------------------------------------------------------------------------------ golpes, mareo y muerte
@clip('Golpe', .55, 'Guardia', a=.04, b=.22)
def Golpe(t):
    k = K(t, (0, 0), (.07, 1, 'd'), (.50, 0)); G = Guardia(t % 1.6); G.update(raiz=(0, 0, -.05*k), cad=su(G['cad'], (0, -.03*k, 0)), pecho=su(G['pecho'], (-13*k, 12*k, 5*k)), cab=su(G['cab'], (-7*k, 18*k, -9*k)), parp=(.20 + .70*k,)*2, boca=16*k, alas=ala(.40 + .25*k, alza=16 + 16*k, barre=6, codo=6, muneca=-6), alitas=(10 + 24*k, 8 + 14*k), chisme=ch(t, .55, 'agarra', salta=.05*campana(t, .12, .12)), fx=junta(plumas(t, .02, (.1, 1.0, .1), 3, 0, .48, .45, .3, .3, .9), estrella(t, .0, (.10, 1.0, .30), 0, .7))); return G
@clip('Golpe_fuerte', 1.6, 'Guardia', a=.04, b=.28)
def Golpe_fuerte(t):
    """Vuelan plumas... y se le escapa un «¡COC!». Se tapa el pico con el escudo y mira si alguien escuchó."""
    k = K(t, (0, 0), (.09, 1, 'd'), (.50, .35), (.75, 0)); z = K(t, (0, 0), (.30, -.24, 'd'), (1.05, -.24), (1.45, 0)); tp = pulso(t, .46, .60, 1.08, 1.30); la = K(t, (.62, 0), (.72, -26), (.84, -26), (.94, 26), (1.08, 26), (1.2, 0)); G = Guardia(t % 1.6)
    es_ = mv(t, G['escudo'], (.44, .60, esc((-.060, 1.035, .440), (.06, .20, 1), e='pecho')), (1.10, 1.40, G['escudo'])); P = dict(D=camino(t, (.02, PG['D']), (.16, su3(PG['D'], z=-.26)), (1.05, su3(PG['D'], z=-.26)), (1.25, PG['D']), alto=.08), I=camino(t, (.14, PG['I']), (.30, su3(PG['I'], z=-.22)), (1.24, su3(PG['I'], z=-.22)), (1.45, PG['I']), alto=.06))
    G.update(raiz=(0, 0, z), pies=P, cad=su(G['cad'], (0, -.05*k, 0)), pecho=su(G['pecho'], (-24*k + 4*tp, 16*k, 6*k)), cab=su(G['cab'], (-16*k + 4*tp, 22*k + la*.6, -12*k)), mira=(la, 0), parp=(.20 + .75*k*(t < .3) - .16*tp,)*2, pup=1 - .4*tp, ceno=(26*(1 - tp),)*2, cejas=((-.004 + .016*tp, 8 - 12*tp),)*2, boca=30*max(k*(t < .4), campana(t, .36, .09)), escudo=es_, alas=ala(.40 + .55*k, alza=16 + 22*k, barre=6 - 14*k, codo=6, muneca=-6), alitas=(10 + 30*k - 24*tp, 8 + 14*k), colaa=(-16*k, .1*k), chisme=ch(t, 1.6, 'agarra' if t < .5 else 'risa', salta=.09*campana(t, .14, .14)), fx=junta(plumas(t, .02, (.05, 1.0, .1), 9, 0, 1.25, .75, .5, .9, 1.1), estrella(t, .0, (.14, .96, .34), 0, .9), puff(t, .16, (.14, .01, -.30), 0, 3, .5, .2), puff(t, .30, (-.14, .01, -.10), 3, 3, .5, .2), sudor(t, .62, 1.15, 1))); return G
def su3(p, **k): return {q: (v + k[q] if q in k else v) for q, v in p.items()}

@clip('Aturdida_loop', 2.0)
def Aturdida(t, T=2.0):
    """Ve gallinas. Justo ella."""
    c, s = math.cos(TAU*t/T), math.sin(TAU*t/T); s2 = math.sin(2*TAU*t/T)
    return g_(cad=(.045*s, -.060 + .012*s2, .025*c), cadg=(4, 0, -4*s), pecho=(7 + 4*c, 6*s, 7*s), cab=(6 + 7*c, 9*s, 10*c), pies=dict(D=pie(.06, 0, -.05, 0, 30), I=pie(-.05, 0, .07, 0, -26)), lanza=mu((.440, .640, .200), (-6 + 3*c, 0, 6 + 5*s)), manos=dict(D=toma('Lanza', .06), I=toma('Escudo')), escudo=esc((-.430 + .02*s, .500, .160), (-.75, .1, .7)), alas=(ala(.26 + .04*s, alza=-6 + 4*c), ala(.30 - .04*s, alza=-8 - 4*c)), alitas=((-30 + 8*s, -6), (-26 - 8*s, -6)), parp=(.24, .36), ceno=(-6, -6), bajo=(0, 0), abre=1.04, pup=.002, mareo=1.0, cejas=((.012, -8), (.004, -4)), boca=11 + 5*s2, lengua=.7, chisme=ch(t, T, 'susto', giro=(-6, 0, -8*s)), fx=gallis(t, 0, T, vel=1/T, sale=False), ritmo=rit(T), luzl=0.0)

T_MUE = 8.2
def _muerte(t, L=None):
    """Clava la rodilla. De la bolsa se escapa la lista, rueda, se desenrolla entera... y en el último renglón, sin tachar, dice BRUNILDA. La digna era ella. Se abre el puente."""
    q = T_MUE if L else t; a = resp(t, L/2) if L else resp(t, 2.6); s1 = seno(t, L) if L else 0.0; T1, TR0, TR1, TN, TP, TV = .95, 1.70, 2.85, 3.05, 4.35, 5.70
    k = K(q, (.18, 0), (T1, 1, 'a'), (T1 + .12, .94), (T1 + .30, 1)); gol = campana(q, .10, .12); cans = pulso(q, 1.05, 1.3, TN - .25, TN); lee = pulso(q, TN - .15, TN + .12, 4.10, 4.40); arr = pulso(q, TP - .15, TP + .35, 5.55, 6.10); paz = sube(q, 5.60, 6.60); son = sube(q, 3.45, 3.80)
    pies = dict(D=camino(q, (.15, PG['D']), (.50, pie(.045, 0, .150, 0, 20)), alto=.05), I=camino(q, (.40, PG['I']), (T1, pie(-.02, .0, -.270, 66, -10)), alto=.05)); lanK = alto((.300, .690 - .02*paz, .330), (-.10, 1, .02)); lan = mv(q, LG, (.20, T1 - .10, lanK)); es_ = mv(q, EG, (.55, 1.25, esc((-.500, .285, .160), (-.72, .30, .62))))
    I = mv(q, toma('Escudo'), (1.20, 1.55, pa('I', (-.130, .790, .230), (.75, .25, .1), (.1, 0, -1), codo=(1.1, -.6, -.2))), (TN + .15, TN + .60, pa('I', (-.070, .850, .215), (.65, .62, .1), (.1, 0, -1), codo=(1.1, -.6, -.2))), (TP - .10, TP + .50, pa('I', (-.400, 1.020, .330), (-.35, .72, .55), (.3, .5, -.6), codo=(1.2, -.4, -.2))), (5.60, 6.20, toma('Lanza', -.10, codo=(1.1, -.6, -.2))))
    lar = K(q, (TR0, .5), (TR0 + .30, 1.2), (TR1, 11, 'a')); f = lim((q - 1.30)/.26); py = .30*(1 - f*f) + .022 + .05*abs(math.sin(math.pi*lim((q - 1.56)/.16)))*(q > 1.56); pz = .22 + .14*f; perg = None if q < 1.30 else dict(lugar=mu((-.140, py, pz), (0, 7, 0), lim((q - 1.28)*12)), largo=lar, piso=(.12, 0, 1), cae=V(.12, -.15 if f >= 1 else -1, 1 if f >= 1 else .3), onda=.0, brilla=lim((q - TN)*4)*(1 + .06*math.sin(TAU*t*(2/L if L else .5))))
    pz_ = K(q, (TN, 0), (TN + .10, 1, 'r')); C = 'susto' if q < 2.6 else ('alerta' if q < 5.4 else 'duerme'); CH = ch(t, L or 8.2, C); CH = CH if q < 5.4 else _mezc(ch(t, L or 8.2, 'alerta'), dict(ch(t, L or 8.2, 'duerme'), giro=(4, 70, -20), brazos=((96, -26), (96, -26))), sube(q, 5.4, 6.2))
    pu = lambda i: sube(q, TP + .10*i, TP + .10*i + .22)
    def fx(e):
        o = {}
        for i in range(10): w = pu(i)*(1 + .015*math.sin(TAU*t/(L or 4.1)*2 + i)); o[f'FxPuente{i}'] = dict(p=e.P[f'FxPuente{i}'], s=max(.002, w)) if w > .01 else dict(p=e.P[f'FxPuente{i}'], s=.002)
        u = lim((q - TV)/2.1)
        if .0 < u < 1:          # el alma sube por el puente
            g_f = e.m.puente if hasattr(e.m, 'puente') else PUENTE; v = u*u*(3 - 2*u)*.93; b0 = V(-.02, 1.05, .0); p1 = g_f(min(1, v)) + V(0, .34 + .05*math.sin(9*u), 0); w = suave(lim(u/.22)); p = b0*(1 - w) + p1*w + V(0, .22*math.sin(math.pi*w), 0); d = g_f(min(1, v + .05)) - g_f(max(0, v - .02)); R = lleva_a(d if w > .5 else V(-.5, .8, .3)); sc = .85*lim(u*9)*lim((1 - u)*4); o['FxAlma'] = dict(p=p, g=R, s=max(.002, sc)); fl = math.sin(TAU*2.2*u*2.1)
            for l, g in (('D', 1), ('I', -1)): o['FxAlma' + l] = dict(p=e.P['FxAlma' + l], g=(0, 0, g*30*fl), s=1.0)
        return o
    return g_(respira=.5 + a*(1 + cans), cad=(0, -.050 - .205*k, .02*k), cadg=(3 + 5*k, -10*(1 - k), 0), pecho=(7 - 12*gol + 5*k + 5*cans*a - 9*arr + 3*paz + .8*a, 4*(1 - k), .8*s1), cab=(-5 - 12*gol + 6*k*(1 - lee)*(1 - arr) + 17*lee - 20*arr + 7*paz, 6*(1 - k) - 4*lee - 26*arr - 6*paz, 4*lee - 8*arr + 8*paz), pies=pies, lanza=lan, manos=dict(D=toma('Lanza', .06, codo=(1.1, -.5, -.3)), I=I), puno=(1, .75), escudo=es_, mira=(-4*lee - 22*arr, -20*lee + 14*arr), parp=(lim(.20 + .30*cans + .10*lee*(1 - pz_) - .20*pulso(q, TN, TN + .10, 3.4, 3.7) + .16*son*(1 - paz) + .82*paz),)*2, bajo=(.25 - .25*k + .45*son,)*2, ceno=(26 - 20*k - 8*son,)*2, pup=1 + .25*lee, cejas=((-.004 + .018*lee + .012*arr + .004*paz, 8 - 16*k),)*2, boca=16*gol + 9*cans*a + 12*pulso(q, TN, TN + .1, 3.5, 3.8), alas=mezcla(mezcla(AG, ala(.10, alza=-6, barre=4), k), ala(.13, alza=-7, barre=-32), paz), alitas=(10 - 34*k + 40*pulso(q, TN, TN + .12, 5.5, 6.4) - 2*a, 8*(1 - k)), luz=max(lim((q - TN)*3)*(1 - .9*paz), 0.0), colaa=(10*k, 0), chisme=CH, perg=perg,
              fx=junta(fx, estrella(q, .02, (.1, .95, .32), 0, 1.1), plumas(q, .04, (0, 1.0, .05), 6, 0, 1.6, .7, .5, 1.0), puff(q, T1 - .03, (-.12, .02, .02), 0, 6, .6, .3), puff(q, 1.56, (-.10, .02, .40), 6, 3, .35, .14), brillos(q, TN, lambda e: e.perg_fin + V(0, .16, 0), 4, 0, .16, .7, .12, .7) if q > TN else {}, plumas(t, 5.75, (-.05, 1.35, .05), 8, 6, 2.3, .75, .5, 1.6, 1.0) if not L else {}), ritmo=rit(L or 8.2))
PUENTE = lambda u: V(-.55 - 1.7*u, .02 + 3.6*math.sin(u*math.pi*.5)**1.05, -.55 - 2.6*u)
@clip('Muerte', T_MUE, 'Guardia', None, a=.05)
def Muerte(t): return _muerte(t)
@clip('Derrotado_loop', 4.4)
def Derrotado(t): return _muerte(t, 4.4)
