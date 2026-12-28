"""Lo que hace el Escorpión pistolero cuando no está atacando: sus gracias, sus marchas, los golpes que recibe y la muerte (motor: pistolero_actor.py).

Todo sale del adjetivo. Siete Tiros vive como si alguien lo estuviera filmando: camina lento, mira de lado, sopla el humo. Cuando va en serio se echa el
poncho al hombro (Te_vio). Dos chistes se repiten: la pistola se le cae justo cuando hay público y Rulo se la trae como a un perro; cuando por fin le sale
perfecto (Celebra), no lo vio nadie. Y todos cuentan seis balas, pero la séptima la dispara la cola. Se cierra en la muerte: el séptimo tiro es una flor.
"""
import math
import numpy as np
import actor
from prismas import *
try: from prismas import cruz
except ImportError: from numpy import cross as cruz
from pistolero_actor import *
from actor import polvo, estrella, _lista, vuela, cae, cadena
X, Y, Z = X_, Y_, Z_; RR = RULO_R

# ------------------------------------------------------------------------------ ayudas
def mu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('mundo', tuple(float(x) for x in p), g, s)
def en(e, p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar(e, tuple(float(x) for x in p), g, s)
def mv(t, A, *pasos): return cadena(t, A, *[(a, b, dict(B) if isinstance(B, dict) else B) for a, b, B in pasos])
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
def boca_(e, d=(0, 0, 0)): return e._en('arma')[1](BOCA_A + np.asarray(d, float))          # la boca del revólver
def rulo_(e, d=(0, 0, 0)): return e._en('rulo')[1](d)
def recuerda(e, clave, t, t0, fn):
    """Mide algo una sola vez, en el momento t0, y lo sigue contestando después."""
    M = e.__dict__.setdefault('mem', {})
    if t < t0: M.pop(clave, None); return fn()
    if clave not in M: M[clave] = fn()
    return M[clave]
def lleva_a(d): return lleva(Z, uni(np.asarray(d, float)))
def su(a, b, w=1.0): return tuple(x + y*w for x, y in zip(a, b))
def rit(T): return dict(mareo=TAU*max(1, round(7.5*T/TAU))/T, quel=TAU*max(1, round(14*T/TAU))/T)

# ------------------------------------------------------------------------------ Rulo
def can(t, T=4.0, animo='calma', **k):
    """Qué hace Rulo sentado en la montura. animo: calma, alerta, fiesta, susto, duerme."""
    c = lambda s: max(1, round(T/s)); s1, s2 = seno(t*c(2.0), T), seno(t*c(1.3), T, .3); jad = abs(math.sin(math.pi*t*c(.34)/T)); q = dict(giro=(3*s2, 14*s1, 5*s2), menea=22*math.sin(TAU*t*c(.42)/T), orejas=(6*s2, 6*s1), boca=.55 + .35*jad, aplasta=1 + .02*jad)
    if animo == 'alerta': q.update(giro=(-6, 0, 3*s1), menea=8*s1, orejas=(24, 14), boca=.25, lengua=.002, cejas=(-.010, 16))
    elif animo == 'fiesta': h = abs(math.sin(math.pi*t*c(.42)/T)); q.update(salta=.075*h, ojos='risa', boca=1.0, menea=34*math.sin(TAU*t*c(.21)/T), giro=(-10, 12*s1, 8*s2), orejas=(26*h, 26*h), aplasta=.92 + .14*h)
    elif animo == 'susto': q.update(giro=(14, 0, 2.0*math.sin(TAU*t*c(.11)/T)), menea=-34, orejas=(-34, -40), boca=.05, cejas=(.012, -20), aplasta=.86, salta=-.02)
    elif animo == 'duerme': q.update(ojos='cierra', boca=.12 + .2*resp(t, T/c(2.0)), lengua=1.0, giro=(12, 14, 10), menea=4*s1, orejas=(-26, -40), aplasta=.93 + .06*resp(t, T/c(2.0)))
    q.update(k); return perro(**q)
def rueda(t, t0, t1, a, b, **k):
    """Rulo rueda por el mundo de a hasta b, con vueltas enteras (sale y llega con la cara para adelante)."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = lim((t - t0)/(t1 - t0)); u = u*u*(3 - 2*u)*.6 + u*.4; d = b - a; L = math.hypot(d[0], d[2]); n = max(1, round(L/(TAU*RR))); return dict(k, lugar=mu(a + d*u, (0, math.degrees(math.atan2(d[0], d[2])), 0)), rueda=360*n*u, salta=.05*abs(math.sin(math.pi*2*n*u))*(0 < u < 1))
def brinco(t, t0, t1, de, a, alto=.30, **k):
    """Salto de un lugar a otro."""
    u = lim((t - t0)/(t1 - t0)); return dict(k, lugar=[(1 - suave(u), de), (suave(u), a)], salta=alto*4*u*(1 - u), orejas=(40*math.sin(math.pi*u), 40*math.sin(math.pi*u)), aplasta=1 - .22*campana(t, t0, .10) - .24*campana(t, t1 + .03, .10) + .10*math.sin(math.pi*u))
SILLA = en('montura', RULO)

# ------------------------------------------------------------------------------ posturas
MI = dict(D=garra((.430, .790, .330), (.42, .88, .10), (-.25, .10, -1), codo=(1.1, -.75, -.35)), I=garra((-.375, .600, .270), (.80, -.10, .42), (.15, 1, .10), codo=(1.4, .05, -.65)))          # la pistola al hombro y la otra en el cinto
MG = dict(D=garra((.400, .700, .480), (-.12, .04, 1), (0, 1, 0), codo=(1.1, -.55, -.55)), I=garra((-.500, .800, .420), (.24, .42, .88), (-.45, .80, -.40), codo=(1.2, -.55, -.35)))          # apuntando desde la cadera
RETUERCE = garra((-.330, .915, .330), (.50, .82, .06), (-.6, .3, .6), 'cabeza', codo=(1.2, -.55, .05))          # la pinza izquierda en la punta del bigote
CINTO = MI['I']
C_I = rabo((0, 1.905, -.450)); C_G = rabo((.200, 1.900, -.120), (-.10, -.32, 1), (.12, .30, -1))
QUI = con(manos=MI, pinza=(.02, .18), parp=(.40, .36), cejas=((-.002, 4), (.006, -4)), cola=C_I, bigote=(0, 0))
PG = {n: paso(*(np.array(REST[n][:2])*1.07), REST[n][2]) for n in NP}
QG = con(manos=MG, pinza=(.02, .50), pies=PG, cad=(0, -.060, .0), cadg=(2, 0, 0), pecho=(7, 6, 0), cab=(-3, -6, 0), sombrero=(-1, 0, 0), parp=(.36, .36), ceno=(12, 12), cejas=((-.006, 15), (-.006, 15)), bajo=(.25, .25), boca=('M', 1.0), cola=C_G, colaf=.45, hombro=1.0, rodillas=.15, bigote=(-4, -6), rulo=dict(cejas=(-.010, 16)))
def q_(b=None, **k): return con(QUI if b is None else b, **k)
def g_(**k): return con(QG, **k)

# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 2.02, .10), dura=.8, tam=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxAviso': dict(p=V(*c) + V(0, .03*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=tam*K(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002)))}
def zetas(t, T, c=(.12, 1.10, .20)):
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
def corazones(t, t0, donde, n=4, cada=.14, dura=1.1, sube_=.40, tam=1.0, R=.16):
    def f(e):
        o = {}
        for i in range(n):
            u = (t - t0 - i*cada)/dura
            if 0 <= u <= 1: o[f'FxCorazon{i % 5}'] = dict(p=(donde(e) if callable(donde) else V(*donde)) + V(R*math.sin(2.4*i + u*4), sube_*u, .06*math.cos(2.4*i)), g=(0, 0, 16*math.sin(u*9 + i)), s=max(.002, tam*(.7 + .3*(i % 2))*lim(u*7)*lim((1 - u)*3)))
        return o
    return f
def notas(t, a, b, donde, n=5, dura=1.5, dire=(.32, .55, .10), tam=1.0):
    """Notas que van saliendo una detrás de otra entre los segundos a y b."""
    def f(e):
        o = {}
        for i in range(n):
            s0 = a + dura*i/n; k = math.floor((t - s0)/dura); u = (t - s0)/dura - k; nace = s0 + k*dura
            if t >= s0 and nace < b: o[f'FxNota{i}'] = dict(p=(donde(e) if callable(donde) else V(*donde)) + V(*dire)*u + V(.07*math.sin(u*8 + i*2), 0, 0), g=(0, -15, 16*math.sin(u*7 + i)), s=max(.002, tam*lim(u*7)*lim((1 - u)*3)))
        return o
    return f
def onda(t, t0, c, R=1.0, dura=.55, alto=1.0, k=0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.20 + .80*(1 - (1 - u)**2.2)); return {f'FxOnda{k}': dict(p=V(*c), g=(0, 30*u, 0), s=np.array([r, max(.05, alto*(1 - u*u)), r]))}
def marca(t, t0, t1, c, s=1.0, k=0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {f'FxMarca{k}': dict(p=V(*c), g=(0, 60*t, 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def franja(t, t0, t1, p, yaw=0.0, s=1.0, k=0):
    u = lim((t - t0)/.22)*(1 - lim((t - t1)/.14)); return {f'FxMarcaL{k}': dict(p=V(*p), g=(0, yaw, 0), s=max(.002, s*u*(1 + .03*math.sin(t*20))))} if u > 0 else {}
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
def humo(t, t0, c, n=4, n0=0, tam=.6, dura=.9, sube_=.38, cada=.07, abre=.08, dire=(0, 0, 0)):
    """Humo de pólvora. c: punto, o función del actor que se mide en el instante t0."""
    if not t0 <= t <= t0 + dura + n*cada: return {}
    def f(e):
        out = {}; q = np.asarray(recuerda(e, ('hu', t0, n0), t, t0, lambda: c(e)) if callable(c) else c, float)
        for i in range(n):
            u = (t - t0 - i*cada)/dura
            if 0 <= u <= 1: out[f'FxHumo{(n0 + i) % 10}'] = dict(p=q + V(*dire)*(1 - (1 - u)**2) + V(abre*math.sin(i*2.4 + 3*u), sube_*u, abre*.5*math.cos(i*2.4)), g=(0, 60*u + 40*i, 30*u), s=max(.002, tam*(.35 + .8*u)*lim(u*9 + .2)*lim((1 - u)*3)))
        return out
    return f
def humito(t, a, b, donde, n0=0, tam=.34):
    """El hilito de humo que queda saliendo del cañón."""
    def f(e):
        o = {}
        for i in range(3):
            u = ((t - a)/.75 + i/3) % 1.0
            if a < t < b: o[f'FxHumo{n0 + i}'] = dict(p=donde(e) + V(.03*math.sin(u*8 + i), .30*u, 0), g=(0, 60*u, 20*i), s=max(.002, tam*(.3 + .8*u)*lim((1 - u)*3)*lim((t - a)*5)*lim((b - t)*5)))
        return o
    return f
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
    if desde <= t <= hasta: k = int((t - desde)/h); b = B(t); [o.update(puff(t, desde + k*h, (b[0] + (-1)**(k + j)*.40, 0, b[1] - .35 + .5*j), n0 + 2*j, 2, tam, .14, h*1.0, .08, semi=k)) for j in range(max(1, n//2))]
    return o

# ------------------------------------------------------------------------------ disparar
VEL_BALA = 13.0
def dispara(t, t0, i, hacia, boca=boca_, vel=VEL_BALA, impacto=True, casq=True, tam=1.0, hum=True, fog=1.0):
    """Una bala: fogonazo, estela, impacto, humo y casquillo. hacia: punto del mundo (o función del actor); la boca se mide en el instante del tiro."""
    if t < t0 - 1e-6: return {}
    def f(e):
        o = {}; b = recuerda(e, ('b', i, t0), t, t0, lambda: np.asarray(boca(e), float)); h = np.asarray(hacia(e) if callable(hacia) else hacia, float); d = h - b; L = float(np.linalg.norm(d)); R = lleva_a(d); tv = max(.034, L/vel); u = (t - t0)/tv
        if t - t0 < .10: o[f'FxFogon{i % 2}'] = dict(p=b + uni(d)*.02, g=R @ rz(1.3*i + 9*(t - t0)), s=max(.002, tam*fog*(1.15 - 6*(t - t0))))
        if u < 1: o[f'FxBala{i % 12}'] = dict(p=b + d*lim(u + .10), g=R, s=np.array([tam, tam, tam*min(1.0, .35 + 1.6*u*L)]))
        elif impacto and t - t0 - tv < .20: w = (t - t0 - tv)/.20; o[f'FxImpacto{i % 4}'] = dict(p=h, g=(70*i, 40*i, 160*w), s=max(.002, tam*(.45 + .75*w**.5)*lim((1 - w)*2.2)))
        if casq and t - t0 < .8: w = t - t0; p = b - uni(d)*.40 + V(.35*w + .05, 1.5*w - 4.5*w*w + .05, -.2*w); p[1] = max(.03, p[1]); o[f'FxCasq{i % 6}'] = dict(p=p, g=(900*w, 300*w, 40*i), s=lim((.8 - w)*8)*tam)
        return o
    return junta(f, humo(t, t0 + .03, lambda e: boca(e), 2, (2*i) % 10, .42*tam, .6, .22, .05, .04) if hum else {})
def patada(t, *T0, sube_=.05, baja_=.20):
    """El culatazo de cada tiro: 0 a 1, golpe seco y vuelta."""
    v = 0.0
    for t0 in T0:
        u = t - t0
        if 0 <= u < sube_: v = max(v, u/sube_)
        elif sube_ <= u < sube_ + baja_: w = 1 - (u - sube_)/baja_; v = max(v, w*w)
    return v
def mira_a(p, a, k=0.0, up=(0, 1, 0), codo=(1.1, -.5, -.5), giro_=0.0, l='D'):
    """La pinza en el punto p del mundo con el arma apuntando a a; k = patada."""
    p = np.asarray(p, float); d = uni(np.asarray(a, float) - p - V(0, .15, 0)); lat = uni(cruz(Y, d)); d2 = uni(d*math.cos(rad(26*k)) + cruz(d, lat)*math.sin(rad(26*k))); return garra(tuple(p - d*.075*k + V(0, .035*k, 0)), tuple(d2), up, 'mundo', codo)


# ------------------------------------------------------------------------------ reposos
def Idle(t, T=4.0):
    a = resp(t, T/2); s1 = seno(t, T); s2 = seno(t, T, .25); mx = K(t, (0, 0), (.5, 20), (1.3, 20), (1.8, -8), (2.9, -8), (3.4, 0), (4, 0)); tw = pulso(t, 1.55, 1.85, 2.75, 3.10); vu = math.sin(TAU*2*(t - 1.85)/.9) if 1.85 < t < 2.75 else 0.0
    ret = garra((-.330 + .012*vu, .915 + .014*math.cos(vu*2), .330), (.50, .82, .06), (-.6 + .5*vu, .3, .6), 'cabeza', codo=(1.2, -.55, .05)); I = mv(t, dict(CINTO, p=(-.375, .600 + .010*a, .270)), (1.45, 1.85, ret), (2.75, 3.15, dict(CINTO, p=(-.375, .600 + .010*a, .270))))
    return q_(respira=a, cad=(.018*s1, -.010 + .012*a, 0), cadg=(0, 0, 1.6*s1), pecho=(1.2*a - 1, .10*mx, -2.0*s1), cab=(1.5*a - 2 - 3*tw, .60*mx, 4*s2 - 4*tw), sombrero=(-6 + 1.5*s2, 0, 2*s1), mira=(mx*.7, -4 + 3*s2), parp=(.40 + .62*parpadea(t, 1.0, 3.3), .36 + .66*parpadea(t, 1.0, 3.3) + .10*tw), cejas=((-.002 + .012*tw, 4 - 8*tw), (.006 + .014*tw, -4 - 8*tw)), manos=dict(D=garra((.430 + .006*s1, .790 + .012*a, .330), (.42 + .03*s2, .88, .10), (-.25, .10, -1), codo=(1.1, -.75, -.35)), I=I), pinza=(.02, .18 - .10*tw + .06*vu),
              bigote=((0, 0), (5*tw + 3*vu*tw, 26*tw + 20*vu*tw)), cola=rabo((.045*s2, 1.905 + .018*a, -.450 + .02*s1), (.05*s2, -.36, 1)), rulo=can(t, T), ritmo=rit(T))
def Guardia(t, T=1.6):
    a = resp(t, T); s1 = seno(t, T); s2 = seno(t, T, .25)
    return g_(respira=a, cad=(.020*s1, -.060 - .014*a, 0), cadg=(2, 0, 1.5*s1), pecho=(7 + 1.5*a, 6 + 3*s1, -2*s1), cab=(-3 - 1.5*a, -6 - 3*s1, 1.5*s2), manos=dict(D=garra((.400 + .010*s1, .700 + .014*s2, .480), (-.12 + .02*s1, .04 + .02*s2, 1), (0, 1, 0), codo=(1.1, -.55, -.55)), I=garra((-.500 + .015*s1, .800 - .028*s2, .420 - .015*s1), (.24, .42, .88), (-.45, .80, -.40), codo=(1.2, -.55, -.35))),
              pinza=(.02, .52 - .46*campana(t, .55, .13) - .46*campana(t, .85, .13)), martillo=.0, cola=rabo((.200 + .055*s1, 1.900 + .022*s2, -.120 + .02*s2), (-.10 + .06*s1, -.32 + .03*s2, 1), (.12, .30, -1)), bigote=(-4 + 2*s2, -6 + 3*s1), rulo=can(t, T, 'alerta'), ritmo=rit(T))
REPO = dict(Idle=(Idle, 4.0), Guardia=(Guardia, 1.6))

# ------------------------------------------------------------------------------ una acción sale de un reposo y vuelve a otro
def _sombrero(x): return x if isinstance(x, (dict, list)) else en('cabeza', tuple(COP), tuple(x))
COP = None          # lugar del sombrero en la cabeza (lo pone animar)
def _funde(a, b, w):
    """Mezcla dos posturas completas: w = 0 es a, w = 1 es b."""
    if w <= 0: return a
    if w >= 1: return b
    o = dict(a); ju = lambda x, y: [(q*(1 - w), h) for q, h in _lista(x)] + [(q*w, h) for q, h in _lista(y)]
    for k in BASE:
        x, y = a[k], b[k]
        if k == 'manos': o[k] = {l: ju(x[l], y[l]) for l in 'DI'}
        elif k in ('cola', 'arma'): o[k] = ju(x, y)
        elif k == 'pies': o[k] = {n: _mezp(x.get(n) or paso(*REST[n]), y.get(n) or paso(*REST[n]), w) for n in NP}
        elif k == 'rulo': o[k] = _mezr(x, y, w)
        elif k == 'sombrero':
            if isinstance(x, (dict, list)) or isinstance(y, (dict, list)): o[k] = x if w < .5 else y
            else: o[k] = tuple(np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)
        elif k == 'bigote': f = lambda q: np.array((q, q) if np.isscalar(q[0]) else q, float); o[k] = tuple(map(tuple, f(x)*(1 - w) + f(y)*w))
        elif k == 'gira': o[k] = x + ((y - x + 180) % 360 - 180)*w
        elif k in ('boca', 'luz', 'descalza', 'balas', 'dinas', 'reloj', 'cartel', 'armonica', 'fx', 'final', 'ritmo'): o[k] = x if w < .5 else y
        elif isinstance(x, (int, float)): o[k] = x*(1 - w) + y*w
        else: o[k] = tuple(map(tuple, np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)) if np.ndim(x) > 1 else tuple(np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)
    return o
def _mezp(a, b, w):
    if a['en'] != b['en']: return a if w < .5 else b
    return {k: (a[k]*(1 - w) + b[k]*w if k != 'en' else a[k]) for k in a}
def _mezr(a, b, w):
    o = {}
    for k in RUL0:
        x, y = a.get(k, RUL0[k]), b.get(k, RUL0[k])
        if k == 'ojos': o[k] = x if w < .5 else y
        elif k == 'rueda': o[k] = x + ((y - x + 180) % 360 - 180)*w
        elif k == 'lugar': o[k] = x if y is None else (y if x is None else [(q*(1 - w), l) for q, l in _lista(x)] + [(q*w, l) for q, l in _lista(y)])
        elif k == 'w': o[k] = (x if a.get('lugar') is not None else 0.0)*(1 - w) + (y if b.get('lugar') is not None else 0.0)*w
        elif isinstance(x, (int, float)): o[k] = x*(1 - w) + y*w
        else: o[k] = tuple(np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w)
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

def anda(t, B, h=.16, y=0.0, abre=1.0, giro_=(0, 0), **k):
    """El cuerpo recorre B(t) = (x, z, rumbo) y las ocho botas pisan solas."""
    b = B(t); return dict(raiz=(b[0], y, b[1]), girar=(giro_[0], b[2], giro_[1]), pies=patea(t, B, h, abre=abre, **k))
def marcha(t, v, h, abre=1.0, **k): return cinta(patea(t + 64*h, lambda u: (0, v*u, 0), h, abre=abre, **k), (0, v*(t + 64*h)))


# ------------------------------------------------------------------------------ gracias
@clip('Malabares', 6.0, 'Idle')
def Malabares(t):
    """Gira la pistola, la tira por detrás de la espalda... y se le cae. Disimula. Rulo se la trae en la boca, como un palito."""
    TL, TC, TP = 1.55, 2.12, 4.62; gi = -K(t, (.25, 0), (.55, 360, 'a'), (1.25, 2160, 'l'), (1.50, 2520, 'd')); piso = V(.62, .055, .60)          # suelta, cae, se la devuelven
    v0 = V(.10, 3.0, .15)
    def vuelo(u): x = V(.55, 1.05, .30) + v0*u - V(0, 5.6*u*u, 0) + V(.25*u, 0, .35*u); return x
    al = mu(piso, (0, 100, 86)); g_caida = (380*(t - TL)/(TC - TL), 100, 86*lim((t - TL)/(TC - TL)))
    if t < TL: ar = EN_MANO
    elif t < TC: u = t - TL; w = lim(u/(TC - TL)); p = vuelo(u)*(1 - w) + piso*w + V(0, .9*4*w*(1 - w)*.55, 0); ar = mu(p, g_caida)
    elif t < 3.30: b_ = .10*abs(math.sin(math.pi*(t - TC)/.16))*lim((TC + .32 - t)*6); ar = mu(piso + V(0, b_, 0), (0, 100 + 60*lim((t - TC)*4)*0, 86))
    elif t < TP: ar = en('rulo', (-.19, -.06, .185), (0, 90, 0))
    else: ar = [(1 - sube(t, TP, TP + .14), en('rulo', (-.19, -.06, .185), (0, 90, 0))), (sube(t, TP, TP + .14), dict(EN_MANO))]
    A, Bp, C = (.40, RR, -.30), (.66, RR, .46), (.70, RR, .52)          # Rulo: baja, va, la toma, vuelve
    if t < 2.45: r = can(t, 6, 'fiesta' if t < TL else 'alerta')
    elif t < 2.80: r = dict(can(t, 6), **brinco(t, 2.45, 2.80, SILLA, mu(A, (0, 40, 0)), .34))
    elif t < 3.25: r = dict(can(t, 6), **rueda(t, 2.80, 3.25, A, Bp))
    elif t < 5.05: m_ = math.sin(TAU*4.5*t); f_ = sube(t, 3.36, 3.62); r = dict(can(t, 6), lugar=mu(V(*C) + V(-.10*f_, 0, -.06*f_), (0, 18 - 190*0 + K(t, (3.25, 0), (3.60, -160)), 0)), giro=(K(t, (3.20, 0), (3.32, 34, 'd'), (3.50, -14), (4.6, -16)), 0, 0), menea=40*m_, boca=.35, lengua=.002 if 3.3 < t < TP else 1.0, ojos='risa' if t > 3.55 else 'abre', orejas=(10 + 10*m_, 10 - 10*m_), salta=.03*abs(m_)*f_)
    else: r = dict(can(t, 6, 'fiesta'), **brinco(t, 5.05, 5.45, mu(V(*C) + V(-.10, 0, -.06), (0, -142, 0)), SILLA, .40))
    abaj = garra((.560, .330, .420), (.35, -.72, .50), (.7, .4, 0), 'mundo', codo=(1.1, .2, -.6)); alto_ = garra((.520, .980 + .05*math.sin(TAU*2.6*t), .360), (.05, .10, 1), (0, 1, 0), codo=(1.1, -.6, -.3)); tira = garra((.470, 1.000, -.180), (.25, .60, -.75), (0, .7, .7), codo=(1.3, .1, -.4)); vac = garra((.560, 1.120, .260), (.20, .90, .35), (-.2, .2, -1), codo=(1.2, -.5, -.2)); nuca = garra((.300, 1.080, -.060), (-.55, .70, -.10), (0, .3, -1), 'cabeza', codo=(1.4, .3, -.1))
    D = mv(t, MI['D'], (.12, .42, alto_), (1.30, 1.52, tira), (1.56, 1.80, vac), (2.20, 2.55, nuca), (3.75, 4.35, abaj), (4.75, 5.25, MI['D'])); I = mv(t, CINTO, (.2, .5, garra((-.52, .70, .30), (-.5, .35, .7), (.3, 1, 0))), (2.2, 2.5, CINTO))
    cer = sube(t, 1.50, 1.62)*(1 - sube(t, 2.06, 2.12)); cul = pulso(t, TC + .02, TC + .10, 4.7, 5.0); son = pulso(t, .4, .6, 1.5, 1.7)
    return q_(respira=resp(t, 2), cad=(0, -.02*cul - .14*pulso(t, 3.9, 4.35, 4.75, 5.15), 0), pecho=(-3*son + 6*cul*(t < 3) + 16*pulso(t, 3.9, 4.35, 4.75, 5.15), 8*son + 20*pulso(t, 3.9, 4.35, 4.75, 5.15), 0), cab=(-6*son + 4*cul - 10*campana(t, TC, .12), K(t, (0, 0), (1.5, 0), (2.1, 0), (2.35, -34), (2.95, -34), (3.2, 30), (4.9, 34), (5.4, 0)), 0), mira=KV(t, (0, (0, 0)), (.4, (18, -4)), (1.45, (18, -4)), (1.62, (10, 26)), (2.05, (10, 26)), (2.16, (26, -26), 'd'), (2.32, (-24, 0)), (2.95, (-26, 4)), (3.2, (26, -20)), (4.8, (22, -22)), (5.3, (0, 0))),
              parp=(.40 + .55*cer - .34*pulso(t, TC, TC + .06, 2.4, 2.7) + .60*parpadea(t, 2.7),)*2, cejas=((.004 + .030*pulso(t, TC, TC + .06, 2.5, 2.8), -14*cul),)*2, feliz=(0, 0), pup=1 - .40*pulso(t, TC, TC + .06, 2.3, 2.6), boca=('O', 1) if TC < t < 2.35 else (('S', 1) if not 2.35 < t < 3.1 else ('O', .7)), manos=dict(D=D, I=I), pinza=(K(t, (0, .02), (.3, .16), (1.45, .16), (1.55, .9), (2.2, .6), (4.3, .6), (TP + .06, .02)), .18), arma=ar, gira=gi if t < TL else 0.0, bigote=(6*son - 8*cul, 14*son - 14*cul), cola=C_I, rulo=r, ritmo=rit(6),
              fx=junta(ting(t, 1.0, lambda e: boca_(e), .8), estrella(t, TC, piso + V(0, .06, 0), 0, .7), puff(t, TC, piso, 0, 4, .45, .20), {} if not 2.3 < t < 3.05 else notas(t, 2.35, 2.75, lambda e: en_cab(e, (.02, 1.02, .42)), 3, .7, (.10, .22, .15), .6), sudor(t, 2.2, 3.1, 1), corazones(t, 4.75, lambda e: rulo_(e, (0, .22, 0)), 3, tam=.7), puff(t, 2.80, A, 4, 3, .4, .16), puff(t, 5.45, (0, .62, -.25), 7, 3, .35, .16)))

@clip('Cartel', 6.2, 'Idle')
def Cartel(t):
    """Rulo le muestra un cartel: SE BUSCA, un peso. ¿Un peso? Tres tiros después vale mil."""
    TT = [2.70, 3.20, 3.70]; L0_ = V(1.30, RR, .52); yaw = -72.0; k = patada(t, *TT); blan = V(1.24, .42, .55)
    if t < .45: r = dict(can(t, 6.2), **brinco(t, .10, .45, SILLA, mu((.55, RR, -.10), (0, 60, 0)), .30))
    elif t < .95: r = dict(can(t, 6.2), **rueda(t, .45, .95, (.55, RR, -.10), tuple(L0_)))
    elif t < 5.15: asu = max(campana(t, a + .05, .16) for a in TT); r = dict(can(t, 6.2), lugar=mu(L0_, (0, K(t, (.95, 72), (1.20, yaw)), 0)), giro=(-8, 0, 3*math.sin(t*46)*pulso(t, 2.35, 2.5, 3.9, 4.1)), ojos='cierra' if any(a - .20 < t < a + .22 for a in TT) else ('risa' if t > 4.1 else 'abre'), cejas=(.014, -20) if 2.2 < t < 4 else (0, 0), boca=.3, lengua=.002, menea=24*math.sin(t*17)*(1 - pulso(t, 2.2, 2.4, 3.9, 4.0)) - 30*pulso(t, 2.2, 2.4, 3.9, 4.0), orejas=(-30*pulso(t, 2.2, 2.4, 3.9, 4.0),)*2, salta=.10*asu)
    elif t < 5.55: r = dict(can(t, 6.2), **rueda(t, 5.10, 5.55, tuple(L0_), (.55, RR, -.10)))
    else: r = dict(can(t, 6.2, 'fiesta'), **brinco(t, 5.55, 5.92, mu((.55, RR, -.10), (0, -120, 0)), SILLA, .36))
    ofe = pulso(t, 1.75, 1.92, 2.45, 2.6); lee = pulso(t, 1.05, 1.3, 1.75, 1.9); org = sube(t, 4.05, 4.35)*(1 - sube(t, 5.6, 5.9)); yp = K(t, (.1, 0), (.6, 18), (1.2, 40), (5.2, 40), (5.7, 0))
    ap = mira_a((.46, .82, .42), blan + V(0, .05*(-1)**int(sum(t > a for a in TT)), 0), k, codo=(.8, -.7, -.7)); sop = garra((.250, .900, .560), (.02, .55, .60), (0, .8, -.5), codo=(1.1, -.8, -.2))
    D = mv(t, MI['D'], (2.30, 2.55, ap), (3.98, 4.30, sop), (5.55, 5.90, MI['D'])); I = mv(t, CINTO, (1.72, 1.95, garra((-.30, .84, .40), (.75, .35, .30), (0, 1, 0), codo=(1.2, -.4, -.5))), (2.45, 2.75, CINTO), (4.10, 4.45, RETUERCE), (5.35, 5.70, CINTO))
    return q_(respira=resp(t, 3.1), cadg=(0, yp*.25, 0), pecho=(4*lee - 6*ofe - 4*org, yp*.45, -3*k), cab=(6*lee - 10*ofe - 6*org, yp*.75, 5*lee), mira=(26*pulso(t, .3, .7, 5.1, 5.6), -14 + 10*org), parp=(.40 + .28*lee - .36*ofe + .30*pulso(t, 2.35, 2.55, 3.9, 4.0) + .15*org, .36 - .10*lee - .32*ofe + .15*org), cejas=((-.004 + .034*ofe, 10*lee - 18*ofe + 12*pulso(t, 2.4, 2.6, 3.9, 4)), (.010*lee + .034*ofe, -14*lee - 18*ofe + 12*pulso(t, 2.4, 2.6, 3.9, 4))), pup=1 - .35*ofe, abre=1 + .12*ofe, boca=('O', 1.1) if ofe > .5 else (('M', 1) if 2.4 < t < 3.9 else ('S', 1)), manos=dict(D=D, I=I), pinza=(.02, .18 + .5*ofe), bigote=((8*ofe, 20*ofe), (8*ofe + 6*org, 20*ofe + 26*org)), balas=6 - sum(t >= a for a in TT) if t < 5.5 else 6, tambor=60*sum(sube(t, a, a + .12) for a in TT), martillo=max(pulso(t, a - .14, a - .06, a - .01, a) for a in TT),
              cola=rabo((.04, 1.905 + .10*ofe, -.450)), colaf=.35, cartel=dict(en('rulo', (.0, .13, .215), (-6, 0, 0), s=K(t, (.30, .3), (.60, 1.0))), ceros=sum(t >= a + .05 for a in TT)) if .30 < t < 5.35 else None, rulo=r, ritmo=rit(6.2),
              fx=junta(aviso(t, 1.76, (.0, 2.0, .1), .7), *[dispara(t, a, i, (lambda i: lambda e: e._en('cartel')[1]((-.012 + .074*i, -.185, .02)))(i), tam=.8) for i, a in enumerate(TT)], humito(t, 4.15, 5.5, lambda e: boca_(e), 7), ting(t, 4.75, lambda e: en_cab(e, (.09, 1.02, .42)), .7, 3), puff(t, .95, L0_ - V(0, .1, 0), 0, 4, .4, .2)))

RELOJ_D, RELOJ_U = (.80, .28, .30), (-.25, .90, -.15)          # la pinza que sostiene el reloj; la esfera mira hacia arriba y hacia él
def _reloj_g():
    z = uni(V(*RELOJ_D)); y = V(*RELOJ_U); y = uni(y - z*np.dot(y, z)); M = np.column_stack([cruz(y, z), y, z]); n = uni(V(-.22, .80, -.36)); u = V(.80, .30, .45); u = uni(u - n*np.dot(u, n)); return M.T @ np.column_stack([cruz(u, n), u, n])
RELOJ_G = _reloj_g()
@clip('Retrato', 5.6, 'Idle')
def Retrato(t):
    """Mira para los lados, saca el reloj y lo abre: suena la canción de cuna. Un beso al retrato... ¿alguien vio? Acá no pasó nada."""
    ab = K(t, (1.05, 0), (1.30, 1, 'r'), (4.02, 1), (4.12, 0, 'a')); ve = pulso(t, 1.2, 1.5, 3.85, 4.0); be = campana(t, 3.15, .34); sus = pulso(t, 4.0, 4.1, 5.1, 5.3); ham = math.sin(TAU*.62*(t - 1.2))
    bol = garra((-.170, .640, .400), (.45, -.55, .30), (.2, .6, .7), codo=(1.2, -.3, -.6)); mir = garra((-.200, .740 + .012*ham*ve, .620), RELOJ_D, RELOJ_U, codo=(1.1, -.70, -.35)); bes = garra((-.180, .905, .580), RELOJ_D, RELOJ_U, codo=(1.1, -.75, -.25)); esc = garra((-.330, .560, -.050), (.40, -.30, -.70), (.2, .8, .4), codo=(1.4, .1, -.4))
    I = mv(t, CINTO, (.55, .85, bol), (.85, 1.20, mir), (2.70, 3.05, bes), (3.30, 3.65, mir), (4.02, 4.18, esc), (4.95, 5.30, CINTO)); w = pulso(t, .82, .95, 4.10, 4.25)
    return q_(respira=resp(t, 2.8), cad=(.02*ham*ve, 0, 0), pecho=(3*ve - 4*sus, -6*ve, 3*ham*ve), cab=(K(t, (0, 0), (.9, 0), (1.3, 17), (2.8, 17), (3.1, 9), (3.4, 15), (3.95, 15), (4.08, -8, 'd'), (5.2, -4)), K(t, (0, 0), (.12, 30, 'd'), (.38, 30), (.55, -30, 'd'), (.80, -30), (1.2, -12), (3.95, -12), (4.10, 34, 'd'), (4.45, 34), (4.62, -34, 'd'), (5.0, -34), (5.4, 0)), 6*ham*ve + 5*be), mira=KV(t, (0, (0, 0)), (.12, (26, 0)), (.40, (26, 0)), (.55, (-26, 0)), (.85, (-26, 0)), (1.2, (-6, -22)), (3.95, (-6, -20)), (4.10, (28, 2)), (4.45, (28, 2)), (4.62, (-28, 2)), (5.0, (-28, 2)), (5.4, (0, 0))), parp=(.40 - .06*ve + .62*be - .22*sus,)*2, cejas=((.004 + .026*ve - .004*sus, -20*ve + 14*sus),)*2, bajo=(.25*ve,)*2, feliz=(1.0*(be > .75), 1.0*(be > .75)), boca=('O', 1.0) if be > .25 or 4.35 < t < 5.0 else (('M', 1) if sus > .5 else ('S', 1)),
              manos=dict(D=MI['D'], I=I), pinza=(.02, K(t, (0, .18), (.7, .5), (.92, .05), (4.05, .05), (4.9, .18))), bigote=(-6*ve + 10*be, -8*ve + 18*be - 6*sus), sombrero=(-6 - 17*pulso(t, .9, 1.3, 3.9, 4.05), 0, 0), reloj=dict(lugar=en('I', (.02, .075, .175), RELOJ_G, s=1.25*max(.05, w)), abre=ab, hora=11.92) if w > .02 else None, cola=rc(t, (0, C_I), (1.2, C_I), (1.8, rabo((-.10, 1.86, -.30), (-.05, -.55, 1))), (3.9, rabo((-.10, 1.86, -.30), (-.05, -.55, 1))), (4.1, C_I)), rulo=can(t, 5.6, 'calma', **(dict(giro=(-4, -20, 10 + 6*ham), ojos='risa', menea=16*ham) if 1.4 < t < 4.0 else {})), ritmo=rit(5.6),
              fx=junta(notas(t, 1.35, 3.5, lambda e: e._en('reloj')[1]((0, .12, .05)), 5, 1.4, (-.22, .55, .05), .75), corazones(t, 3.10, lambda e: e._en('reloj')[1]((0, .10, .06)), 5, .10, 1.0, .45, .9), {} if t < 4.3 else notas(t, 4.40, 4.8, lambda e: en_cab(e, (.02, 1.02, .42)), 3, .7, (.10, .22, .15), .55), sudor(t, 4.1, 4.9, 1)))

@clip('Armonica', 5.2, 'Idle')
def Armonica(t):
    """Una milonga de fogón en la armónica. Rulo le hace la segunda, aullando."""
    to = pulso(t, .55, .75, 4.35, 4.6); x = K(t, (.7, 0), (1.1, 1), (1.6, -1), (2.1, .6), (2.5, -.4), (3.0, 1), (3.6, -1), (4.2, 0)); ham = math.sin(TAU*.77*t); au = pulso(t, 1.75, 1.95, 2.75, 2.95) + pulso(t, 3.15, 3.35, 4.15, 4.35)
    A = garra((-.110 + .035*x, .905, .560), (.52, .74, -.12), (-.2, .2, 1), 'cabeza', codo=(1.2, -.8, -.1)); I = mv(t, CINTO, (.25, .60, A), (4.45, 4.85, CINTO)); w = pulso(t, .32, .45, 4.55, 4.70)
    return q_(respira=resp(t, 1.3), cad=(.03*ham*to, -.03*to, 0), pecho=(4*to, 3*ham*to, 5*ham*to), cab=(8*to + 2*ham, 4*x*to, 6*ham*to), sombrero=(-6 + 8*to, 0, 0), parp=(.40 + .60*to,)*2, cejas=((.006 + .012*to, -16*to),)*2, boca=('O', .9) if to > .5 else ('S', 1), manos=dict(D=MI['D'], I=I), pinza=(.02, .22), bigote=(8*to + 4*ham*to, 10*to + 8*x*to), armonica=dict(en('cabeza', (.045*x, 1.028, .420), (0, 0, 3*x), s=max(.05, w))) if w > .02 else None, cola=rabo((.10*ham*to, 1.905, -.450), (.10*ham*to, -.36, 1)), paja=1 - to, pies={'I0': paso(REST['I0'][0], REST['I0'][1], REST['I0'][2], 0.0, 22*max(0, ham)*to)},
              rulo=can(t, 5.2, 'calma', giro=(-34*au, 0, 6*ham), boca=.15 + 1.0*au*(.75 + .25*math.sin(t*20)), lengua=1 - .8*au, ojos='cierra' if au > .4 else 'abre', orejas=(-30*au, -34*au), menea=14*ham), ritmo=rit(5.2), fx=notas(t, .85, 4.1, lambda e: en_cab(e, (.05*x, 1.05, .46)), 6, 1.5, (.34, .52, .12), .95))

@clip('Duerme_loop', 4.0)
def Duerme(t):
    """La siesta: el sombrero en la cara, las patas recogidas... y la cola, despierta, vigilando y apuntando para todos lados."""
    T = 4.0; a = resp(t, T); s1, s2 = seno(t, T), seno(t, T, .25); vig = K(t, (0, -1), (.35, -1), (.65, .4, 'r'), (1.3, .4), (1.6, 1.1, 'r'), (2.5, 1.1), (2.9, -.2, 'r'), (3.4, -.2), (3.8, -1, 'r'), (4, -1)); al = campana(t, 1.45, .2) + campana(t, 3.15, .2)
    pi = {n: paso(REST[n][0]*.92, REST[n][1]*.90, REST[n][2]) for n in NP}; bra = dict(D=garra((.300, .555, .420), (-.75, .10, .30), (.1, 1, .2), codo=(1.3, -.2, -.6)), I=garra((-.270, .625, .455), (.78, .05, .30), (-.1, 1, .2), codo=(1.3, -.2, -.6)))
    return q_(respira=2.4*a, pies=pi, cad=(0, -.215 + .014*a, 0), cadg=(-2, 0, 0), pecho=(-13 + 2.5*a, 0, 2*s1), cab=(9 - 2*a, 0, 6), sombrero=en('cabeza', (.0, 1.318 + .006*a, .262 + .006*a), (50 + 2*a, 0, -6)), parp=(1.0, 1.0), boca=('O', .55 + .55*a), manos=bra, pinza=(.05, .10), arma=en('lomo', (.215, .760, -.030), (30, 177, 0)), bigote=(-5 + 7*a, -4 + 10*a), paja=1.0, rodillas=.5,
              cola=rabo((.36*vig, 1.70 + .05*al, -.42 + .10*abs(vig)), (.85*vig, -.18, 1.0), (0, .22, -1)), colaf=.6, rulo=can(t, T, 'duerme'), ritmo=rit(T), fx=junta(zetas(t, T, (.10, 1.36, .30)), ting(t, 1.62, lambda e: punta_(e, (0, 0, 0)), .55, 4)))


# ------------------------------------------------------------------------------ marchas
VEL = dict(Caminar_loop=(.92, .16), Correr_loop=(2.75, .075), Acecha_loop=(.55, .18), Retrocede_loop=(-.85, .14))
def _marcha(n): v, h = VEL[n]; return v, h, 8*h
@clip('Caminar_loop', 8*.16)
def Caminar(t):
    """Paso de duelo: lento, balanceado, con las espuelas marcando el compás."""
    v, h, T = _marcha('Caminar_loop'); s1 = seno(t, T/2); s2 = seno(t, T); c4 = seno(t, T/4)
    return q_(pies=marcha(t, v, h, alto=.095, talon=26), respira=.4, cad=(.030*s1, .008*c4, 0), cadg=(0, 5*s1, 4*s1), pecho=(1, -8*s1, -5*s1), cab=(-1 + 1.2*c4, 4*s1, 2*s1), sombrero=(-2, 0, 0), mira=(10*s2, -2), parp=(.46, .42), cejas=((-.004, 8), (.002, 2)), manos=dict(D=garra((.430 + .012*s1, .790 + .012*c4, .330), (.42, .88, .10 + .05*s1), (-.25, .10, -1), codo=(1.1, -.75, -.35)), I=garra((-.420, .600, .200 + .10*s1), (.10, -.35, .90), (-.3, 1, .3), codo=(1.3, -.1, -.7))), pinza=(.02, .24), bigote=(2*c4, 4*c4), cola=rabo((-.07*s1, 1.905, -.450), (-.10*s1, -.36, 1)), rulo=can(t, T, 'calma', giro=(2, 8*s1, 6*s1)), ritmo=rit(T))
@clip('Correr_loop', 8*.075)
def Correr(t):
    """Al galope sobre sí mismo: una mano en el sombrero y Rulo de jinete."""
    v, h, T = _marcha('Correr_loop'); s1 = seno(t, T/2); s2 = seno(t, T); c4 = seno(t, T/4); al = abs(math.sin(TAU*t/T))
    return g_(pies=marcha(t, v, h, alto=.12, talon=34), respira=.8, cad=(.012*s1, -.035 + .034*al, 0), cadg=(4 + 3*s2, 3*s1, 2*s1), pecho=(17 - 3*al, -4*s1, -2*s1), cab=(-14 + 2*al, 0, 0), sombrero=(-4 + 4*al, 0, 0), parp=(.24, .24), manos=dict(D=garra((.470, .760 + .02*c4, .440 + .05*s1), (.05, .20, 1), (0, 1, 0), codo=(1.1, -.5, -.6)), I=garra((-.300, 1.235, .120), (.45, .72, .25), (-.7, .2, .3), 'cabeza', codo=(1.4, .3, .1))), pinza=(.02, .30), bigote=(10 + 4*c4, 14*c4), cola=rabo((.05*s2, 1.62 + .05*al, -.86), (0, .05, 1), (0, .5, -1)), hombro=0.0, viento=(0, 0, -1.6), rulo=can(t, T, 'fiesta', salta=.06*al, giro=(-8, 0, 7*s2)), ritmo=rit(T), fx=patitas(t, lambda u: (0, 0, 0), h, 0, 4, .5))
@clip('Acecha_loop', 8*.18)
def Acecha(t):
    """Se acerca agachado, apuntando, con el sombrero hasta los ojos."""
    v, h, T = _marcha('Acecha_loop'); s1 = seno(t, T/2); s2 = seno(t, T); c4 = seno(t, T/4)
    return g_(pies=marcha(t, v, h, alto=.075, talon=14, abre=1.08), cad=(.014*s1, -.135 + .008*c4, 0), cadg=(3, 2*s1, 0), pecho=(13, 4 - 2*s1, 0), cab=(-9, -4, 0), sombrero=(9, 0, 0), parp=(.48, .48), manos=dict(D=garra((.330, .800 + .006*c4, .560), (-.12, .03, 1), (0, 1, 0), codo=(1.1, -.6, -.5)), I=garra((-.430, .930, .440), (.35, .80, .35), (-.6, .3, .6), codo=(1.2, -.6, -.2))), cola=rabo((.10 + .16*s2, 1.80, -.10), (-.05 - .06*s2, -.30, 1), (.1, .3, -1)), rulo=can(t, T, 'alerta', aplasta=.90), ritmo=rit(T))
@clip('Retrocede_loop', 8*.14)
def Retrocede(t):
    v, h, T = _marcha('Retrocede_loop'); s1 = seno(t, T/2); s2 = seno(t, T); c4 = seno(t, T/4)
    return g_(pies=marcha(t, v, h, alto=.080, talon=-10), cad=(.018*s1, -.050 + .008*c4, 0), cadg=(-2, 3*s1, 0), pecho=(3, 6 - 3*s1, 0), cab=(-2, -6, 0), manos=dict(D=garra((.400, .720 + .008*c4, .500), (-.12, .05, 1), (0, 1, 0), codo=(1.1, -.55, -.55)), I=garra((-.480, .860 + .02*s1, .460), (.20, .60, .75), (-.5, .7, -.3), codo=(1.2, -.5, -.3))), cola=rabo((.16, 1.90, -.16), (-.09, -.32, 1), (.1, .3, -1)), rulo=can(t, T, 'alerta'), ritmo=rit(T))


# ------------------------------------------------------------------------------ cuando ve a alguien, cuando se burla, cuando gana
@clip('Te_vio', 2.2, 'Idle', 'Guardia', b=.30)
def Te_vio(t):
    """Se levanta el ala del sombrero con el cañón, se echa el poncho al hombro (eso es que va en serio), una vuelta a la pistola y apunta."""
    ala = pulso(t, .22, .42, .72, .90); h_ = K(t, (.84, 0), (1.18, 1)); gi = -K(t, (1.22, 0), (1.62, 720, 'l'), (1.72, 720)); sac = campana(t, 1.72, .12)
    ce = garra((.330, 1.045, .470), (-.20, .96, .02), (0, .1, -1), 'cabeza', codo=(1.2, -.7, -.1)); al = garra((.460, .840, .400), (0, .12, 1), (0, 1, 0), codo=(1.1, -.6, -.4)); D = mv(t, MI['D'], (.05, .32, ce), (.80, 1.10, al), (1.66, 1.80, MG['D'])); ech = garra((.120, .760, .420), (.70, .45, .20), (0, .5, 1), codo=(.8, -.6, -.3)); I = mv(t, CINTO, (.62, .84, ech), (.90, 1.12, garra((.080, 1.000, .300), (.75, .55, -.35), (0, .5, 1), codo=(.8, -.3, .1))), (1.20, 1.55, MG['I']))
    return q_(cad=(0, K(t, (0, 0), (1.2, 0), (1.66, .02), (1.80, -.10, 'd'), (2.2, -.06)), 0), pecho=(K(t, (0, 0), (.9, -4), (1.7, -5), (1.82, 12, 'd'), (2.2, 7)), K(t, (0, 0), (.8, -8), (1.1, 12), (2.2, 6)), 0), cab=(-3 - 7*ala + 3*sube(t, 1.6, 1.8), -3*sube(t, 1.0, 1.4), 4*ala), sombrero=(-6 - 13*ala + 5*sube(t, 1.0, 1.3), 0, 0), mira=(0, 4*ala), parp=(.40 - .12*ala + .10*sube(t, 1.0, 1.2), .36 - .10*ala + .12*sube(t, 1.0, 1.2)), ceno=(12*sube(t, .9, 1.2),)*2, cejas=((.012*ala - .006*sube(t, 1, 1.2), -8*ala + 15*sube(t, 1, 1.2)),)*2, boca=('S', 1) if t < 1.1 else ('M', 1), manos=dict(D=D, I=I), pinza=(.02 + .12*pulso(t, 1.2, 1.25, 1.62, 1.72), K(t, (0, .18), (.7, .05), (1.15, .1), (1.5, .5))), gira=gi, hombro=h_, vuelo=.25*campana(t, 1.0, .2), bigote=(8*sac, 10*sac), martillo=pulso(t, 1.78, 1.84, 2.05, 2.15),
              cola=rc(t, (0, C_I), (.9, C_I), (1.3, rabo((.05, 2.02, -.46), (0, .1, 1)), 'r'), (1.78, C_G, 'r')), rulo=can(t, 2.2, 'alerta'), ritmo=rit(2.2), fx=junta(aviso(t, .20, (0, 2.0, .10), .7), ting(t, .46, lambda e: boca_(e), .8, 0), ting(t, 1.80, lambda e: boca_(e), 1.1, 1), puff(t, 1.80, (.4, 0, .4), 0, 3, .4, .2), puff(t, 1.80, (-.4, 0, .4), 3, 3, .4, .2)))
@clip('Se_calma', 1.7, 'Guardia', 'Idle', b=.35)
def Se_calma(t):
    gi = -K(t, (.15, 0), (.85, 1080, 'l'), (.95, 1080)); D = mv(t, MG['D'], (.05, .30, garra((.480, .860, .380), (.05, .12, 1), (0, 1, 0), codo=(1.1, -.6, -.4))), (.90, 1.25, MI['D']))
    return q_(QG, cad=(0, K(t, (0, -.06), (.8, -.02), (1.4, 0)), 0), pecho=(K(t, (0, 7), (.9, -2), (1.7, 0)), 0, 0), cab=(-2, 0, 3*pulso(t, .5, .8, 1.2, 1.5)), ceno=(12*(1 - sube(t, .3, .8)),)*2, bajo=(.25*(1 - sube(t, .3, .8)),)*2, cejas=((K(t, (0, -.006), (.9, .002)), K(t, (0, 15), (.9, 0))),)*2, parp=(.40 + .6*parpadea(t, .95),)*2, boca=('S', 1), manos=dict(D=D, I=mv(t, MG['I'], (.55, 1.0, CINTO))), pinza=(.02 + .12*pulso(t, .15, .25, .85, .95), .3), gira=gi, hombro=1 - sube(t, .55, 1.0), sombrero=(K(t, (0, -1), (1, -6)), 0, 0), cola=rc(t, (0, C_G), (.9, C_I)), bigote=(0, 0), rulo=can(t, 1.7, 'fiesta'), fx=ting(t, .95, lambda e: boca_(e), .8, 0))
@clip('Burla', 3.4, 'Guardia')
def Burla(t):
    """Sopla el humo del cañón y pregunta si eso es todo."""
    so = pulso(t, .30, .50, .95, 1.10); ha = pulso(t, 1.45, 1.55, 2.60, 2.75); si = abs(math.sin(TAU*3.6*(t - 1.45)))*ha; enc = pulso(t, 1.40, 1.60, 2.55, 2.85)
    sop = garra((.215, .905, .575), (.02, .62, .50), (0, .7, -.6), codo=(1.1, -.85, -.2)); cos_ = garra((.560, .820, .340), (.45, .30, .75), (-.4, .9, 0), codo=(1.1, -.5, -.5)); D = mv(t, MG['D'], (.08, .34, sop), (1.12, 1.45, cos_), (2.75, 3.10, MG['D'])); I = mv(t, MG['I'], (.15, .45, CINTO), (1.25, 1.55, garra((-.560, .820, .340), (-.45, .30, .75), (.4, .9, 0), codo=(1.1, -.5, -.5))), (2.75, 3.10, MG['I']))
    return q_(QG, pecho=(-2 - 5*enc, 0, 0), hombros=((0, .05*enc, 0), (0, .05*enc, 0)), cab=(-4 + 6*so - 3*enc - 2*si, 0, 11*enc), sombrero=(-7, 0, 0), ceno=(0, 0), bajo=(0, 0), parp=(.42 + .25*so, .40 + .25*so + .2*enc), cejas=((.004 + .004*enc, 6), (.004 + .028*enc, -12*enc)), mira=(0, -8*so), boca=('O', 1.0) if so > .3 else (('A', .15 + .75*si) if ha > .2 else ('S', 1)), manos=dict(D=D, I=I), pinza=(.02, .3 + .5*enc), bigote=(12*so + 5*si, 10*so + 8*si), cola=rc(t, (0, C_G), (.5, C_I), (2.7, C_I), (3.1, C_G)), hombro=1.0, rulo=can(t, 3.4, 'fiesta' if enc > .3 else 'calma'),
              fx=junta(humito(t, 0.02, .70, lambda e: boca_(e), 0, .45), humo(t, .62, lambda e: boca_(e), 5, 3, .55, .8, .10, .05, .06, (.10, .12, .55))))
@clip('Celebra', 5.6, 'Guardia', 'Idle', b=.35)
def Celebra(t):
    """Ganó. Y ahora sí: la pistola gira, pasa por la espalda, vuela, da la vuelta por detrás de la cola y cae sola en la mano. Perfecto. ¿Quién lo vio? Nadie."""
    TA, TB = 1.65, 2.75; gi = -K(t, (.20, 0), (.45, 360, 'a'), (1.45, 2520, 'l'), (1.62, 2880, 'd')) if t < TA else (-K(t, (TB, 0), (TB + .55, 1080, 'd')))
    if TA <= t < TB: u = (t - TA)/(TB - TA); p = V(.50, 1.02, .30)*(1 - u) + V(.52, 1.05, .34)*u + V(-.55*math.sin(math.pi*u), 1.60*4*u*(1 - u)*.80, -.75*math.sin(math.pi*u)); ar = mu(p, (-1080*u, 40*math.sin(math.pi*u), 0))
    else: ar = EN_MANO
    alt = garra((.500, 1.020 + .04*math.sin(TAU*2.6*t), .300), (.05, .15, 1), (0, 1, 0), codo=(1.1, -.6, -.3)); esp = garra((.470, .840, -.160), (.10, .30, -.80), (0, 1, .3), codo=(1.4, .1, -.4)); rec = garra((.520, 1.050, .340), (.05, .10, 1), (0, 1, 0), codo=(1.1, -.6, -.3)); pose_ = garra((.560, 1.080, .180), (.55, .82, .10), (-.3, .1, -1), codo=(1.1, -.6, -.3)); ohh = pulso(t, 3.55, 3.70, 4.9, 5.2); cae_ = garra((.420, .620, .360), (.10, -.25, 1), (0, 1, 0), codo=(1.1, -.3, -.6))
    D = mv(t, MG['D'], (.05, .30, alt), (.80, 1.02, esp), (1.12, 1.36, alt), (TA, TA + .10, rec), (3.05, 3.30, pose_), (4.15, 4.55, cae_), (5.05, 5.40, MI['D'])); I = mv(t, MG['I'], (.1, .4, garra((-.54, .78, .30), (-.45, .45, .7), (.3, 1, 0))), (3.05, 3.30, garra((-.600, 1.000, .260), (-.70, .70, .20), (.5, .5, -.6), codo=(1.1, -.5, -.3))), (4.15, 4.55, CINTO)); po = pulso(t, 3.05, 3.25, 3.9, 4.2)
    return q_(QG, respira=resp(t, 1.4), raiz=(0, 0, 0), cad=(0, .02*po - .05*ohh, 0), hombro=1 - sube(t, 4.2, 4.9), vuelo=.30*campana(t, 3.15, .25), pecho=(-6*po + 8*ohh*(t > 4.1), 0, 0), cab=(K(t, (0, 0), (1.6, 0), (1.9, -20), (2.6, -16), (3.1, -10), (3.6, -6), (4.2, 12), (5.0, 12), (5.4, 0)), K(t, (0, 0), (3.60, 0), (3.78, 36, 'd'), (4.02, 36), (4.20, -36, 'd'), (4.45, -36), (4.7, 0)), 0), sombrero=(-6, 0, 0), ceno=(0, 0), bajo=(0, 0), mira=KV(t, (0, (10, 6)), (1.6, (14, 6)), (2.0, (0, 26)), (2.7, (12, 18)), (3.1, (0, 4)), (3.75, (28, 0)), (4.02, (28, 0)), (4.2, (-28, 0)), (4.45, (-28, 0)), (4.7, (0, -14)), (5.4, (0, 0))),
              parp=(.30 + .55*pulso(t, 3.0, 3.15, 3.45, 3.55) - .10*pulso(t, 3.6, 3.7, 4.4, 4.5) + .3*(t > 4.6),)*2, cejas=((.014 + .012*pulso(t, 3.6, 3.7, 4.5, 4.7), -10 - 14*ohh),)*2, boca=('A', .9) if 2.80 < t < 3.55 else (('O', .8) if 3.7 < t < 4.4 else (('M', 1) if 4.4 < t < 5.3 else ('S', 1))), manos=dict(D=D, I=I), pinza=(K(t, (0, .02), (.2, .16), (1.60, .16), (1.68, .8), (2.6, .8), (2.74, .10), (3.2, .02)), .3 + .4*po), gira=gi, arma=ar, bigote=(10*po - 12*ohh, 20*po - 16*ohh), cola=rc(t, (0, C_G), (.4, C_I), (3.05, C_I), (3.2, rabo((0, 2.02, -.45), (0, .1, 1)), 'r'), (4.2, C_I)), rulo=can(t, 5.6, 'duerme'), ritmo=rit(5.6),
              fx=junta(ting(t, 1.1, lambda e: boca_(e), .7, 0), ting(t, 2.2, lambda e: e._en('arma')[1]((0, .15, .2)), 1.0, 1), brillos(t, 2.78, lambda e: garra_(e, 'D', (0, .1, .1)), 5, 0, .36, .6, .05, 1.0), estrella(t, 2.76, V(.52, 1.18, .45), 0, .8), zetas(t, 2.8, (.10, .98, -.24)) if t > 3.4 and t < 5.2 else {}))


# ------------------------------------------------------------------------------ cuando le pegan
@clip('Golpe', .55, 'Guardia', a=.04, b=.22)
def Golpe(t):
    k = K(t, (0, 0), (.07, 1, 'd'), (.30, .25), (.55, 0)); return q_(Guardia(t % 1.6), cad=(0, -.05 - .04*k, -.05*k), pecho=(7 - 20*k, 6 + 14*k, 0), cab=(-3 + 16*k, -6 - 12*k, 8*k), sombrero=(-1 - 14*k, 0, 6*k), parp=(.36 + .6*k,)*2, cejas=((.02*k, -18*k + 15*(1 - k)),)*2, boca=('A', .6) if k > .3 else ('M', 1), bigote=(-14*k, -20*k), cola=rabo((.20 - .1*k, 1.90 - .08*k, -.12 - .30*k), (-.1, -.32 + .3*k, 1), (.12, .30, -1)), rulo=can(t, .55, 'susto', salta=.10*k), fx=estrella(t, .0, V(.10, .84, .42), 0, .9))
@clip('Golpe_fuerte', 1.35, 'Guardia', a=.04, b=.26)
def Golpe_fuerte(t):
    """Le vuela el sombrero. Abajo tenía otro."""
    k = K(t, (0, 0), (.09, 1, 'd'), (.45, .6), (.9, .1), (1.35, 0)); TS = .98; u = lim((t - .06)/(TS - .06)); so = [(1 - lim((u - .75)*4), mu(V(0, 1.42, .06)*(1 - u) + V(0, 1.42, -.04)*u + V(.10*math.sin(math.pi*u), 1.05*4*u*(1 - u)*.70, -.45*math.sin(math.pi*u)), (-720*u, 200*u*0, 0))), (lim((u - .75)*4), en('cabeza', tuple(COP), (-1, 0, 0)))] if .06 < t < TS else (-1 - 8*campana(t, TS + .04, .10), 0, 0)
    B = lambda s: (0, -.26*sube(s, .02, .32) + .26*sube(s, .72, 1.10), 0); vis = pulso(t, .30, .40, .90, .98)
    return q_(QG, **anda(t, B, .12), cad=(0, -.06 - .07*k, 0), pecho=(7 - 34*k, 6*(1 - k), 6*k), cab=(-3 + 22*campana(t, .10, .14) - 16*vis, 0, 10*k), sombrero=so, abre=1 + .15*vis, pup=1 - .35*vis, mira=(0, 28*vis), parp=(.36 + .6*campana(t, .10, .16) - .30*vis,)*2, ceno=(12*(1 - lim(k + vis)),)*2, cejas=((.03*lim(k + vis), -22*lim(k + vis) + 15*(1 - lim(k + vis))),)*2, boca=('A', 1.0) if t < .5 else (('O', 1) if t < .95 else ('M', 1)), manos=dict(D=mv(t, MG['D'], (.0, .12, garra((.56, .98, .28), (.45, .60, .60), (-.4, .8, -.2))), (.7, 1.05, MG['D'])), I=mv(t, MG['I'], (.0, .12, garra((-.58, 1.02, .26), (-.45, .70, .50), (.4, .7, -.3))), (.7, 1.05, MG['I']))), bigote=(-12*k + 14*vis, -20*k + 26*vis), cola=rc(t, (0, C_G), (.12, rabo((0, 1.75, -.72), (0, .4, 1)), 'd'), (.95, C_G)), rulo=can(t, 1.35, 'susto', salta=.14*k), hombro=1.0, fx=junta(estrella(t, 0, V(.06, .84, .42), 0, 1.3), chispas(t, 0, (0, .85, .40), 8, 0, 1.6, .5, .8), aviso(t, .34, (.0, 2.35, 0), .5, .7), puff(t, .10, (.3, 0, .1), 0, 4, .6), puff(t, .16, (-.3, 0, .1), 4, 4, .6), ting(t, TS + .02, lambda e: en_cab(e, (.20, 1.52, .20)), .8, 2)))
@clip('Mareado_loop', 2.0)
def Mareado(t):
    T = 2.0; c, s = math.cos(TAU*t/T), math.sin(TAU*t/T); s2 = seno(2*t, T)
    def pajaritos(e):
        o = {}; q = en_cab(e, (0, 1.72, .08))
        for i in range(5): a = TAU*(t/T + i/5); o[f'FxEstrella{i}'] = dict(p=q + V(.40*math.sin(a), .05*math.sin(2*a), .34*math.cos(a)), g=(0, 200*t/T*0 + 360*t/T, 0), s=.55)
        return o
    return q_(cad=(.05*s, -.10 + .012*s2, .03*c), cadg=(3*c, 0, 5*s), pecho=(5*c + 2, 8*s, 11*s), cab=(5*c - 3, 12*s, 14*c), sombrero=(-10, 0, 9), mareo=1.0, parp=(.12, .12), cejas=((.012, -16),)*2, boca=('A', .45), manos=dict(D=garra((.520, .420 + .02*s, .330 + .06*c), (.15, -.85, .45), (.2, .4, 1), codo=(1.1, .1, -.6)), I=garra((-.440, .460 + .02*c, .330 - .06*s), (.0, -.80, .55), (-.2, .4, 1), codo=(1.1, .1, -.6))), pinza=(.02, .5), bigote=(-14 + 3*s, -22 + 5*c), cola=rabo((.30*s, 1.45 + .10*c, -.50), (.2*s, -.8, .8), (0, .2, -1)), colaf=.15, rulo=can(t, T, 'calma', giro=(8*c, 360*t/T, 12*s), ojos='abre', boca=.9), rodillas=.1, ritmo=rit(T), fx=pajaritos)

# ------------------------------------------------------------------------------ la muerte de cine
T_MUE = 10.4; TPOP = 8.55; SOMB = V(-1.12, .050, .66)
def _muerte(t, L=None):
    """Tres despedidas, porque a la primera nadie se muere en las películas. Rulo le deja el sombrero en el pecho. La cola se levanta, apunta, tiembla todo el mundo... y el séptimo tiro es una flor."""
    tt = t if L is None else T_MUE; ham = seno(t, L) if L else 0.0; s_ = ks
    baja_ = K(tt, (0, -.06), (.25, -.02), (.9, -.10), (1.35, -.34, 'a'), (1.65, -.33), (2.05, -.13, 's'), (3.10, -.13), (3.45, -.35, 'a'), (3.95, -.35), (4.30, -.20), (5.05, -.20), (5.45, -.365, 'a')); pec = K(tt, (0, 7), (.10, -26, 'd'), (.6, -10), (.95, 16), (1.35, 34, 'a'), (1.7, 32), (2.05, -8), (3.05, -10), (3.45, 30, 'a'), (3.95, 28), (4.3, -14), (5.0, -16), (5.48, -47, 'a'), (5.62, -43), (5.8, -45)); cb = K(tt, (0, -3), (.10, 18, 'd'), (.6, -8), (1.35, 18), (1.7, 20), (2.05, -6), (2.5, -14), (3.05, -10), (3.45, 22), (3.95, 20), (4.3, -10), (5.0, -14), (5.48, 10), (5.7, 17), (6.0, 15)); lad = K(tt, (0, 0), (.6, 6), (1.0, -8), (1.35, 0), (2.05, 4), (3.05, 3), (4.3, -4), (5.48, 5)); trem = math.sin(tt*41)*(pulso(tt, .3, .6, 1.1, 1.3) + .5*pulso(tt, 1.75, 1.9, 2.0, 2.1) + .5*pulso(tt, 3.98, 4.1, 4.2, 4.3))
    B = lambda s: (0, -.18*sube(s, .0, .3) + .10*sube(s, .5, .9), 6*math.sin(s*5)*(s < 1.2)); fin = sube(tt, 5.35, 5.6); cie = sube(tt, 5.55, 5.85); hab = pulso(tt, 2.15, 2.25, 2.95, 3.05) + pulso(tt, 4.38, 4.46, 4.92, 5.0); sil = abs(math.sin(tt*15))*hab
    pecho_ = garra((.110, .800, .400), (-.72, .35, -.30), (.1, .3, 1), codo=(1.1, -.6, -.2)); cielo_ = garra((-.480, 1.160, .420), (.10, .90, .40), (-.3, .3, -1), codo=(1.1, -.6, -.2)); PI = garra((-.560, .100, .420), (-.55, -.12, .70), (0, 1, .1), 'mundo', codo=(1.1, .4, -.3)); PD = garra((.600, .100, .360), (.60, -.10, .62), (0, 1, .1), 'mundo', codo=(1.1, .4, -.3)); caido = garra((-.400, .300, .420), (.1, -.8, .5), (0, .5, 1), codo=(1.1, .2, -.5))
    D = mv(tt, MG['D'], (.05, .16, garra((.54, .92, .26), (.5, .5, .6), (-.4, .8, -.2))), (.32, .55, pecho_), (5.25, 5.55, PD)); I = mv(tt, MG['I'], (.05, .16, garra((-.56, 1.0, .26), (-.5, .7, .5), (.4, .7, -.3))), (.50, .85, garra((-.52, .74, .40), (-.3, .2, .9), (0, 1, 0))), (1.15, 1.40, caido), (1.80, 2.15, cielo_), (3.05, 3.40, caido), (4.05, 4.36, cielo_), (5.25, 5.55, PI))
    # la pistola cae al principio y Rulo la trae al final
    TG = .34; pg = V(.78, .055, .62); ug = lim((tt - .10)/(TG + .12)); ar = [(1 - ug, dict(EN_MANO)), (ug, mu(pg + V(0, .50*4*ug*(1 - ug), 0), (300*ug*(1 - ug), 120, 86*ug)))] if tt < .60 else mu(pg, (0, 120, 86))
    # el sombrero vuela en la última caída
    us = lim((tt - 5.42)/.62); en_pe = en('pecho', (.060, .545, .375), (64, 0, 6)); en_ru = en('rulo', (0, .02, .30), (62, 0, 0))
    if tt <= 5.42: so = (K(tt, (0, -1), (.1, -14, 'd'), (.6, 2), (1.4, 8), (2.1, -6), (3.4, 6), (4.3, -6)), 0, 4*math.sin(tt*3)*(tt < 5))
    elif tt < 6.98: so = mu(V(0, 1.02, -.30)*(1 - us) + SOMB*us + V(0, .62*4*us*(1 - us), 0), (8*math.sin(us*14)*(1 - us), 220*us, 12*math.sin(us*17)*(1 - us)))
    elif tt < 7.75: w = sube(tt, 6.98, 7.10); so = [(1 - w, mu(SOMB, (0, 220, 0))), (w, en_ru)]
    else: w = sube(tt, 7.75, 7.95); so = [(1 - w, en_ru), (w, en_pe)]
    # Rulo
    A, D2 = V(-.50, RR, .40), V(-.84, RR, .52); wm = lambda f: math.sin(TAU*f*tt)
    base = can(tt, T_MUE, 'susto'); tri = dict(menea=-30, orejas=(-34, -40), cejas=(.016, -24), boca=.05, lengua=1.0)
    if tt < 5.60: r = dict(base, aplasta=.9, ojos='abre'); r.update(cejas=(.012, -20))
    elif tt < 5.95: r = dict(can(tt, T_MUE), **dict(tri, **brinco(tt, 5.60, 5.95, SILLA, mu(A, (0, -20, 0)), .22)))
    elif tt < 6.75: em = campana(tt, 6.25, .12) + campana(tt, 6.55, .12); r = dict(can(tt, T_MUE), **dict(tri, lugar=mu(A + V(.10*em, 0, 0), (0, 70, 0)), giro=(16*em, 0, 0)))          # lo empuja con el hocico: levántate
    elif tt < 7.02: r = dict(can(tt, T_MUE), **dict(tri, **rueda(tt, 6.75, 7.02, tuple(A), tuple(D2))))
    elif tt < 7.55: r = dict(can(tt, T_MUE), **dict(tri, lugar=mu(D2*(1 - sube(tt, 7.12, 7.5)) + V(-.40, RR, .34)*sube(tt, 7.12, 7.5), (0, K(tt, (7.02, -30), (7.25, 80)), 0)), giro=(-20, 0, 0), salta=.03*abs(wm(4))))
    elif tt < 8.10: r = dict(can(tt, T_MUE), **dict(tri, **brinco(tt, 7.55, 7.80, mu((-.40, RR, .34), (0, 80, 0)), en('pecho', (-.215, .985, .300), (0, 60, 0)), .10)))
    else:
        w = sube(tt, 8.10, 8.35); mir = pulso(tt, 8.25, 8.35, 30, 31); feli = tt > TPOP + .25; r = dict(can(tt, T_MUE), **dict(tri, lugar=[(1 - w, en('pecho', (-.215, .985, .300), (0, 60, 0))), (w, mu(V(-.52, RR, .30), (0, 60, 0)))], giro=(-24*mir*(not feli) - 12*feli + 3*ham, 0, 4*ham), orejas=(8, 8) if feli else (-30, -34), menea=(12*ham if L else 10*wm(2)) if feli else -20, ojos='abre', cejas=(.012, -14)))
    # la cola: cae, y al final se levanta sola
    CA = rabo((-.62, .16, -.78), (-.7, -.10, .5), (-.4, .4, -.5), 'mundo'); AP = rabo((.10, 1.44, .02), (-.05, -.50, 1), (.1, .3, -1), 'mundo'); OF = rabo((.16, 1.16, .26), (-.18, -.70, .50), (.2, .3, -1), 'mundo'); tem = math.sin(tt*52)*pulso(tt, 8.05, 8.2, 8.5, 8.55)*.012
    co = rc(tt, (0, C_G), (.15, rabo((0, 1.75, -.72), (0, .4, 1)), 'd'), (.8, C_I), (1.35, rabo((.2, 1.30, -.70), (.1, -.6, 1))), (2.1, C_I), (3.1, C_I), (3.45, rabo((.2, 1.25, -.70), (.1, -.6, 1))), (4.3, C_I), (5.1, C_I)) if tt < 5.1 else rc(tt, (5.1, dict(C_I, en='cuerpo')), (5.75, CA, 'a'), (7.90, CA), (8.30, AP, 'r'), (TPOP + .55, AP), (TPOP + 1.15, OF)); co = co if not isinstance(co, dict) else dict(co, g=tuple(np.asarray(co['g'], float) + V(tem + .02*ham, 0, 0)))
    pi = patea(tt, B, .13, hasta=1.2); ab_ = K(tt, (1.0, 1.0), (1.35, 1.12), (5.1, 1.12), (5.45, 1.30)); pi = {n: dict(q, x=q['x']*ab_, z=q['z']*ab_) for n, q in pi.items()}; b = B(tt); ren = campana(tt, 9.3, .4)
    re_ = pulso(tt, 5.95, 6.1, 30, 31); fl = K(tt, (TPOP, .002), (TPOP + .16, 1.35, 'd'), (TPOP + .34, 1.0))
    return q_(QG, raiz=(b[0], 0, b[1]), girar=(0, b[2]*(1 - fin), 0), pies=pi, rodillas=.35*sube(tt, 1.1, 1.4), cad=(.012*trem, baja_, 0), cadg=(-3*fin, 0, 0), pecho=(pec, 0, lad), cab=(cb + 1.5*trem, K(tt, (0, 0), (5.3, 0), (5.7, -14)), K(tt, (0, 0), (5.3, 0), (5.7, -12))), sombrero=so, hombro=1 - sube(tt, 1.0, 1.6), respira=(resp(tt, 1.0)*2 if tt < 5.4 else 0.0), mira=KV(tt, (0, (0, 0)), (.5, (0, -20)), (2.1, (-10, 22)), (3.0, (-14, 24)), (3.5, (0, -10)), (4.35, (-12, 24)), (5.2, (0, 10))), parp=(K(tt, (0, .36), (.08, 1.0), (.3, .12), (1.2, .5), (1.4, 1.0), (1.75, 1.0), (2.05, .42), (3.05, .5), (3.4, 1.0), (4.0, 1.0), (4.3, .5), (5.05, .55), (5.4, 1.0)),)*2, equis=0.0, ceno=(12*(1 - sube(tt, 0, .1)),)*2, bajo=(.25*(1 - sube(tt, 0, .1)),)*2, cejas=((.012 + .010*hab, -20),)*2, feliz=(1.0*(tt > TPOP + .9),)*2, boca=('A', .25 + .7*sil) if hab > .2 else (('A', .8) if tt < .5 else (('S', 1) if tt > TPOP + .6 else ('M', 1))),
              manos=dict(D=D, I=I), pinza=(K(tt, (0, .02), (.1, .8), (.5, .3), (5.5, .35)), K(tt, (0, .5), (1.9, .3), (2.1, .75), (3.2, .3), (4.3, .75), (5.4, .4))), arma=ar, bigote=(-8*fin - 6*(tt < 1) + 5*sil, -18*fin + 6*sil + 26*sube(tt, TPOP + .8, TPOP + 1.2)), paja=1 - sube(tt, 5.42, 5.5), cola=co, colaf=K(tt, (0, .3), (5.2, .2), (5.8, .05), (7.9, .1), (8.2, .8), (30, .8)), flor=fl if tt > TPOP - .01 else 0.0, rulo=r, brinca=0.0 if tt > 5.5 else 1.0,
              reloj=dict(lugar=mu(V(.30, .055, .92), (-68, 18, 0), s=1.15*re_), abre=K(tt, (5.95, 0), (6.35, 1, 'r')), hora=11.92) if re_ > .02 else None,
              fx=junta(estrella(tt, 0, V(.06, .84, .42), 0, 1.4), chispas(tt, 0, (0, .85, .40), 8, 0, 1.6, .5, .8), estrella(tt, .46, pg + V(0, .1, 0), 1, .7), puff(tt, 1.36, (.35, 0, .2), 0, 4, .7, .3), puff(tt, 1.38, (-.35, 0, .2), 4, 4, .7, .3), puff(tt, 3.46, (.35, 0, .2), 0, 4, .7, .3), puff(tt, 3.48, (-.35, 0, .2), 4, 4, .7, .3), puff(tt, 5.48, (.40, 0, .25), 0, 6, .9, .4), puff(tt, 5.52, (-.40, 0, .25), 6, 6, .9, .4), {} if L else notas(tt, 6.35, 7.9, (.30, .16, .92), 4, 1.6, (.10, .50, .05), .7), ting(tt, 8.32, lambda e: punta_(e), 1.1, 2), humo(tt, TPOP, lambda e: punta_(e), 4, 0, .5, .7, .20), brillos(tt, TPOP + .02, lambda e: punta_(e, (0, 0, .14)), 5, 0, .22, .6, .05, .9), corazones(tt, TPOP + .20, lambda e: punta_(e, (0, .05, .16)), 5, .16, 1.2, .42, 1.0, .20)))
@clip('Muerte', T_MUE, 'Guardia', None, a=.05)
def Muerte(t): return _muerte(t)
@clip('Derrotado_loop', 4.0)
def Derrotado(t): return _muerte(t, 4.0)
