"""Las animaciones del Dragón Esmeralda. CLIPS[nombre] = (segundos, bucle, f(t) -> postura). GOLPES[nombre] = segundos en que pega.
Es viejo y pesado: casi no se apura. Avisa con el cuerpo (baja la cabeza, abre las orejas, se le enciende el pecho) y pega una vez, bien."""
import math, numpy as np
from forma import *
from esmeralda_huesos import *

CLIPS, GOLPES = {}, {}
def clip(n, dur, bucle=False, golpes=()):
    def d(f): CLIPS[n] = (dur, bucle, f); GOLPES[n] = golpes; return f
    return d

def vivo(P, t, T=4.0, k=1.0, col=8):
    """Respira, mece la cola, mueve apenas las alas. Todo da vueltas enteras en T segundos."""
    P = {**BASE, **P}; r = sen(t, T); r2 = sen(t, T, .18); c = P['cad']; P['cad'] = (c[0], c[1] + .035*r*k, c[2]); lo = P['lomo']; P['lomo'] = (lo[0] - 1.6*r*k, lo[1], lo[2]); m = P['cab']; P['cab'] = (m[0] + .05*sen(t, T*2 if False else T, .3)*k, m[1] + .06*r2*k, m[2] + .03*r*k); mi = P['mira']; P['mira'] = (mi[0] - 1.2*r2*k, mi[1], mi[2])
    q = P['cola']; P['cola'] = (q[0], q[1], q[2], q[3], q[4] or col, q[5] + TAU*t/T); A = alas2(P['alas']); P['alas'] = {s: {**A[s], 'infla': A[s]['infla'] + .06*r*k, 'sube': A[s]['sube'] + 1.0*r2*k} for s in 'DI'}; return P
def suma(P, **k):
    P = {**BASE, **P}
    for a, v in k.items(): P[a] = tuple(x + y for x, y in zip(P[a], v)) if isinstance(v, tuple) else P[a] + v
    return P
def con(P, **k): return {**P, **k}

# ------------------------------------------------------------------ posturas
CALMA = dict(cab=(0, 5.45, 3.35), mira=(8, 0, 0), parp=(.30, .12), oreja=(4, 0), boca=1.5, cola=(4, 14, -6, 40, 8, 0))
GUARDIA = dict(cad=(0, -.12, 0), cab=(0, 4.75, 4.25), mira=(14, 0, 0), parp=(.12, .05), ceja=(10, 10), oreja=(16, -4), boca=5, lomo=(4, 0, 0), alas=dict(abre=.20, sube=6, infla=.2), cola=(8, -10, -14, -30, 12, 0))
ERGUIDO = dict(cab=(0, 6.0, 3.0), mira=(10, 0, 0), parp=(.2, .05), oreja=(10, -4), lomo=(-5, 0, 0), alas=dict(abre=.10, sube=8), cola=(6, 10, -10, 20, 8, 0))
ECHADO = dict(cad=(0, -1.86, 0), cadg=(-4, 0, 6), lomo=(4, -16, 0), base=(-14, -42), nuca=1.1, cab=(-3.15, 1.02, 3.35), mira=(4, -128, 6), parp=(1.0, .10), oreja=(-22, 18), boca=0, ceja=(-6, -6), pies={'DD': (1.25, 2.35, 8, 0, 0), 'DI': (-1.45, 2.15, -22, 0, 0), 'TD': (1.55, -.95, 14, 0, 0), 'TI': (-1.5, -1.05, -14, 0, 0)}, alas=dict(abre=0, infla=.05), cola=(4, 40, 0, 200, 3, 0))
ALAS = dict(abre=1.0, sube=26, infla=.35, barre=0)

@clip('Idle', 4.0, True)
def idle(t): return vivo(con(CALMA, mira=(8, 7*sen(t, 4), 2*sen(t, 4, .2)), ojos=(6*sen(t, 4, .1), 0), parp=(.30 + .7*camp(t, 2.9, .16), .12), oreja=(4 + 8*camp(t, 1.3, .3), 0)), t)
@clip('Guardia', 2.4, True)
def guardia(t): return vivo(GUARDIA, t, 2.4, 1.3, 14)

@clip('Dormido', 5.0, True)
def dormido(t): r = sen(t, 5.0); return vivo(con(ECHADO, oreja=(-22 + 10*camp(t, 3.2, .25), 18), ojos=(0, 0)), t, 5.0, 1.5, 3)
@clip('Despierta', 7.0)
def despierta(t):
    a = vivo(ECHADO, t, 5, 1.2, 3); a = con(a, parp=(ks(t, (0, 1.0), (.5, 1.0), (.95, .30), (1.15, .75), (1.35, .75), (1.7, .10, 'd'), (3, .15)), .05), oreja=(ks(t, (0, -22), (.35, 8, 'd'), (.8, -8), (2, 14)), 10), ojos=(ks(t, (0, 0), (1.8, 0), (2.1, 16, 'd')), 0))
    m = con(ECHADO, cad=(0, -1.55, 0), lomo=(-4, -8, 0), base=(24, -20), cab=(-1.3, 3.4, 4.1), mira=(12, -34, -8), parp=(.12, .05), oreja=(10, 0)); q = con(GUARDIA, cad=(0, -1.0, .1), lomo=(10, 0, 0), cab=(.3, 3.2, 4.7), mira=(20, 0, 5), pies={}, alas=dict(abre=.25, sube=10))
    return ks(t, (0, a), (2.2, a), (3.5, vivo(m, t, 4)), (4.7, vivo(q, t, 4)), (5.7, vivo(con(ERGUIDO, mira=(16, 0, 0)), t, 4)), (7.0, vivo(ERGUIDO, t, 4)))

@clip('Abre_las_alas', 4.0)
def abre(t):
    b = con(ERGUIDO, cad=(0, -.35, -.1), cab=(0, 5.0, 3.6), mira=(18, 0, 0), alas=dict(abre=.12, sube=-4)); w = con(ERGUIDO, cab=(0, 6.15, 3.2), mira=(4, 0, 0), alas=con(ALAS, sube=34, infla=.55), oreja=(22, -8)); w2 = con(w, alas=con(ALAS, sube=24, infla=.40))
    return vivo(ks(t, (0, ERGUIDO), (.7, b), (1.55, w, 'd'), (2.2, w2), (3.3, w2), (4.0, ERGUIDO)), t, 4)

@clip('Rugido', 3.4, golpes=(.95,))
def rugido(t):
    a = con(GUARDIA, cad=(0, -.30, -.25), lomo=(-7, 0, 0), cab=(0, 5.2, 2.7), mira=(26, 0, 0), boca=2, alas=con(ALAS, abre=.55, sube=8), oreja=(-6, 0)); q = con(GUARDIA, cad=(0, -.20, .20), lomo=(9, 0, 0), cab=(0, 4.55, 4.9), mira=(-3, 0, 0), boca=46, lengua=(14, 0), ceja=(18, 18), parp=(.32, .20), alas=con(ALAS, sube=30, barre=16, infla=.6), oreja=(36, -8)); P = ks(t, (0, GUARDIA), (.75, a), (.98, q, 'd'), (2.5, q), (3.4, GUARDIA)); f = pulso(t, .95, 1.05, 2.2, 2.6)
    P = suma(P, cab=(.035*math.sin(t*61)*f, .05*math.sin(t*53)*f, .03*math.sin(t*47)*f), mira=(1.6*math.sin(t*57)*f, 2*math.sin(t*39)*f, 2.2*math.sin(t*43)*f), boca=3*math.sin(t*66)*f); return vivo(P, t, 3.4)

# ------------------------------------------------------------------ lo que siente
@clip('Ternura', 6.0)
def ternura(t):
    """Acerca el hocico al huevo, le echa el aliento tibio y espera, con la oreja, que le conteste."""
    a = dict(cad=(0, -.35, .1), lomo=(9, 0, 0), base=(6, 0), cab=(.35, 3.25, 4.60), mira=(20, 0, 5), parp=(.42, .18), ceja=(-9, -9), oreja=(-4, 12), boca=1, cola=(2, 24, 0, 70, 6, 0)); b = con(a, cab=(.10, 2.72, 4.95), mira=(15, 0, 8), parp=(.58, .3), boca=7); c = con(a, cab=(.75, 2.75, 4.72), mira=(10, -22, 20), parp=(.78, .35), oreja=(26, 0), boca=0); return vivo(ks(t, (0, a), (1.2, b), (2.7, b), (3.8, c), (5.0, c), (6.0, a)), t, 6, .9)
@clip('Orgullo', 5.0)
def orgullo(t): a = con(ERGUIDO, cab=(-.5, 6.1, 2.9), mira=(2, -26, -4), parp=(.35, .05), oreja=(12, -6)); return vivo(ks(t, (0, ERGUIDO), (1.4, a), (4.0, a), (5.0, ERGUIDO)), t, 5)
@clip('Pena', 6.0)
def pena(t):
    """Baja la cabeza ante el arma de uno que cayó y cierra el ojo."""
    a = con(CALMA, cab=(-.6, 4.3, 4.3), mira=(26, -16, 0), parp=(.35, .15), ceja=(-12, -12), oreja=(-16, 20)); b = con(a, cad=(0, -.45, 0), lomo=(8, -6, 0), base=(8, -8), cab=(-1.1, 2.55, 4.9), mira=(20, -20, -6), parp=(.55, .25), oreja=(-26, 26)); c = con(b, parp=(1.0, .55), cab=(-1.1, 2.45, 4.9), mira=(28, -20, -6)); return vivo(ks(t, (0, a), (1.6, b), (2.8, c), (4.6, c), (6.0, a)), t, 6, .8)
@clip('Desconfia', 5.0)
def desconfia(t):
    """Huele de cerca: dos inhalaciones cortas, ladea la cabeza y entrecierra el ojo de oro."""
    a = con(GUARDIA, cad=(0, -.55, .15), lomo=(10, 0, 0), base=(8, 4), cab=(.1, 2.55, 5.15), mira=(6, 0, 0), parp=(.2, .05), oreja=(20, 0), boca=0); s = camp(t, 1.5, .22) + camp(t, 2.0, .20); b = con(a, cab=(.45, 2.8, 5.0), mira=(9, -24, 17), parp=(.55, .02), ceja=(16, -4), oreja=(30, -4)); P = ks(t, (0, con(GUARDIA)), (1.1, a), (2.4, a), (3.1, b), (4.4, b), (5.0, GUARDIA)); return vivo(suma(P, mira=(-5*s, 0, 0), cab=(0, .05*s, .08*s), oreja=(8*s, 0)), t, 5, .8)
@clip('Desprecio', 3.6)
def desprecio(t): a = con(ERGUIDO, cab=(.7, 6.0, 2.9), mira=(4, 58, 6), parp=(.62, .25), ceja=(4, 4), oreja=(-10, 10)); return vivo(ks(t, (0, ERGUIDO), (.9, con(ERGUIDO, mira=(14, 0, 0), parp=(.5, .2))), (1.9, a), (2.9, a), (3.6, ERGUIDO)), t, 3.6)

# ------------------------------------------------------------------ marchas y vuelo
F_PASO = {'TD': 0.0, 'DD': .25, 'TI': .5, 'DI': .75}
def pisadas(t, ruta, T, apoyo=.66, alto=.42, fases=F_PASO):
    """Cada pie queda clavado donde pisó y viaja al siguiente. ruta(t) -> (x, z, rumbo)."""
    o = {}
    for q, (px, pz) in PIE0.items():
        f = t/T + fases[q]; k = math.floor(f); u = f - k; pl = lambda k_: (lambda x, z, a: (x + math.cos(g_(a))*px + math.sin(g_(a))*pz, z - math.sin(g_(a))*px + math.cos(g_(a))*pz, a))(*ruta((k_ + apoyo/2 - fases[q])*T)); a = pl(k)
        if u < apoyo: o[q] = (*a, 0, 0)
        else: v = (u - apoyo)/(1 - apoyo); b = pl(k + 1); w = v*v*(3 - 2*v); o[q] = tuple(x*(1 - w) + y*w for x, y in zip(a, b)) + (alto*math.sin(math.pi*v)**.9, 34*math.sin(math.pi*min(1, v*1.25))*(1 - v))
    return o
def anda(t, ruta, T, base, bal=1.0, **k):
    x, z, a = ruta(t); f = TAU*t/T; P = con(base, raiz=(x, z), rumbo=a, pies=pisadas(t, ruta, T, **k)); return suma(P, cad=(.10*math.sin(f)*bal, .05*math.cos(2*f)*bal - .06, 0), cadg=(1.2*math.sin(2*f)*bal, 3*math.sin(f)*bal, 3*math.sin(f + .6)*bal), lomo=(1.5*math.cos(2*f)*bal, -7*math.sin(f)*bal, -3*math.sin(f)*bal), cab=(-.10*math.sin(f)*bal, .07*math.cos(2*f + .8)*bal, .05*math.sin(2*f)*bal), mira=(1.5*math.cos(2*f + 1.4)*bal, 0, 0), cola=(0, -9*math.sin(f - .5)*bal, 0, 0, 0, f*.5))
V_PASO, V_CARGA = 2.3, 11.5
@clip('Caminar', 1.6, True)
def caminar(t): return anda(t, lambda q: (0, V_PASO*q, 0), 1.6, con(CALMA, cab=(0, 4.9, 4.1), mira=(12, 0, 0), cola=(6, 0, -8, 0, 8, 0)))
def galope(t, ruta, base, T=.62): f = TAU*t/T; P = con(base, raiz=ruta(t)[:2], rumbo=ruta(t)[2], pies=pisadas(t, ruta, T, .42, .62, {'TD': .0, 'TI': .12, 'DD': .50, 'DI': .60})); return suma(P, cad=(0, .16*math.sin(f), 0), cadg=(6*math.cos(f), 0, 0), lomo=(-9*math.cos(f + .3), 0, 0), cab=(0, .12*math.sin(f + 1), .05*math.cos(f)), mira=(-3*math.cos(f + .5), 0, 0), cola=(0, 0, 0, 0, 0, f*.5))
@clip('Correr', .62, True)
def correr(t): return galope(t, lambda q: (0, V_CARGA*q, 0), con(GUARDIA, cab=(0, 3.7, 5.2), mira=(10, 0, 0), alas=dict(abre=.18, sube=2, barre=-10), cola=(4, 0, -8, 0, 8, 0)))
def aleteo(t, T=1.05, amp=40, centro=12):
    """Baja fuerte y lleno de aire, sube recogiendo la punta."""
    f = (t/T) % 1; s = math.cos(TAU*f); baja = math.sin(TAU*f); return dict(abre=1.0 - .20*max(0, -baja), sube=centro + amp*s, tuerce=9*baja, punta=-14*max(0, -baja) + 6*max(0, baja), infla=.30 + .55*max(0, baja) - .45*max(0, -baja), barre=6*baja)
VUELA = dict(alza=5.0, vuelo=(-10, 0), sueltos=1.0, cab=(0, 5.0, 4.6), mira=(14, 0, 0), oreja=(8, 6), cola=(-4, 0, -10, 0, 10, 0), lomo=(-4, 0, 0))
@clip('Volar', 1.05, True)
def volar(t): return suma(con(VUELA, alas=aleteo(t)), alza=.24*math.sin(TAU*t/1.05), vuelo=(1.5*math.cos(TAU*t/1.05), 0), cola=(0, 0, 0, 0, 0, TAU*t/1.05))
@clip('Planear', 4.0, True)
def planear(t): return vivo(con(VUELA, vuelo=(4, 5*sen(t, 4)), alas=dict(abre=1, sube=9 + 2*sen(t, 4), infla=.45), cola=(-8, 0, 0, 0, 8, 0)), t, 4)

# ------------------------------------------------------------------ reacciones
@clip('Impacto', .7)
def impacto(t): return vivo(ks(t, (0, GUARDIA), (.09, con(suma(GUARDIA, cab=(.35, .25, -.55), mira=(-14, 12, 14), lomo=(-5, 0, 4)), parp=(.75, .5), ceja=(20, 20), boca=20, oreja=(-20, 14)), 'd'), (.7, GUARDIA)), t, 2.4)
@clip('Impacto_fuerte', 1.5)
def impacto2(t): a = con(suma(GUARDIA, cad=(-.35, -.30, -.35), cab=(1.0, -.3, -.9), mira=(-10, 36, 26), lomo=(-8, 8, 9)), parp=(1, .6), ceja=(22, 22), boca=34, oreja=(-24, 20), alas=dict(abre=.6, sube=2)); b = con(suma(GUARDIA, cad=(-.2, -.55, -.2), cab=(.2, -1.2, .1), mira=(16, 10, -10)), parp=(.7, .3), oreja=(-10, 16)); return vivo(ks(t, (0, GUARDIA), (.12, a, 'd'), (.7, b), (1.5, GUARDIA)), t, 2.4)
@clip('Aturdido', 3.0, True)
def aturdido(t): return vivo(con(GUARDIA, cad=(.10*sen(t, 3), -.75, -.1), cadg=(3, 0, 4*sen(t, 3)), cab=(.75*sen(t, 3, .1), 2.9 + .15*sen(t, 1.5), 4.5), mira=(28, 12*sen(t, 3, .2), 16*sen(t, 3, .05)), parp=(.70, .45), oreja=(-20, 24), boca=14, lengua=(-10, 10), alas=dict(abre=.38, sube=-22), ceja=(-8, -8)), t, 3)

# ------------------------------------------------------------------ ataques con el cuerpo
@clip('Zarpazo', 2.6, golpes=(1.25,))
def zarpazo(t):
    a = con(GUARDIA, cad=(-.42, -.22, -.35), cadg=(0, 0, -5), lomo=(-6, 20, -7), cab=(-.6, 4.9, 3.6), mira=(16, 8, -8), pies={'DD': (3.05, .55, 48, 3.05, 38)}, oreja=(26, -6)); b = con(GUARDIA, cad=(-.05, -.42, .25), lomo=(9, -8, 6), cab=(-.35, 3.9, 4.5), mira=(18, -4, 6), pies={'DD': (1.35, 3.75, -14, .42, -10)}, boca=22, oreja=(34, -8), ceja=(18, 18)); c = con(b, lomo=(8, -26, 7), cab=(-1.0, 3.9, 4.1), mira=(16, -20, 8), pies={'DD': (-1.75, 3.10, -52, .30, 0)}); return vivo(ks(t, (0, GUARDIA), (.85, a), (1.08, a), (1.25, b, 'l'), (1.40, c, 'd'), (1.75, c), (2.6, GUARDIA)), t, 2.6)
@clip('Dentellada', 2.6, golpes=(1.20,))
def dentellada(t):
    a = con(GUARDIA, cad=(0, -.45, -.55), lomo=(-9, 0, 0), base=(56, 0), cab=(0, 5.0, 2.2), mira=(22, 0, 0), boca=14, oreja=(-14, 10), ceja=(16, 16)); b = con(GUARDIA, cad=(0, -.55, .75), lomo=(14, 0, 0), base=(-4, 0), cab=(0, 2.2, 6.0), mira=(6, 0, 0), boca=52, oreja=(38, -8), ceja=(20, 20), alas=dict(abre=.45, sube=14)); c = con(b, boca=0, cab=(0, 2.0, 5.9), mira=(14, 0, 0)); d = con(c, cab=(.4, 2.4, 5.4), mira=(2, 0, 16)); return vivo(ks(t, (0, GUARDIA), (.75, a), (1.0, a), (1.14, b, 'l'), (1.22, c, 'l'), (1.55, d), (2.6, GUARDIA)), t, 2.6)
@clip('Coletazo', 3.0, golpes=(1.25, 1.42, 1.6))
def coletazo(t):
    """Gira entero sobre las patas y la cola barre a la altura de las rodillas."""
    g = ks(t, (0, 0), (.80, -34), (1.0, -34), (1.75, 214, 's'), (2.25, 214), (3.0, 360)); ks_ = lambda u: g; ru = lambda q: (0, 0, ks(q, (0, 0), (.80, -34), (1.0, -34), (1.75, 214, 's'), (2.25, 214), (3.0, 360))); fz = pulso(t, 1.0, 1.15, 1.7, 2.1); P = con(GUARDIA, latigo=pulso(t, .95, 1.1, 1.8, 2.2), cad=(0, -.45, 0), rumbo=g, lomo=(6, ks(t, (0, 0), (.8, -22), (1.1, 26), (1.9, 0)), 0), cab=(0, 3.9, 4.2), mira=(16, g + ks(t, (0, 0), (.8, 34), (1.2, 40), (1.9, 0)), 0), alas=dict(abre=.12 + .3*fz, sube=10), cola=(2, ks(t, (0, 0), (.8, 46), (1.15, -34), (1.8, -10), (2.3, 0)), 2, ks(t, (0, 0), (.8, 70), (1.2, -46), (1.7, -8), (2.2, 0)), 4, 0)); mi = P['mira']; P['mira'] = mi
    P['pies'] = pisadas(t, lambda q: (0, 0, ru(q)[2]), .50, .55, .35) if .75 < t < 2.98 else {}; return P if t < 2.98 else con(GUARDIA, rumbo=360)
@clip('Derrumbe', 3.0, golpes=(1.45,))
def derrumbe(t):
    """Se para en dos patas, tapa el sol con las alas y deja caer la montaña."""
    pi = lambda y, z, k=20: {'DD': (1.25, z, 6, y, k), 'DI': (-1.25, z, -6, y + .25, k)}; a = con(GUARDIA, cad=(0, -.55, -.35), lomo=(6, 0, 0), cab=(0, 3.8, 4.0), mira=(24, 0, 0)); b = con(GUARDIA, cad=(0, .05, -.55), cadg=(-34, 0, 0), lomo=(-16, 0, 0), base=(40, 0), cab=(0, 8.1, .9), mira=(26, 0, 0), pies=pi(4.6, 1.55, 60), alas=con(ALAS, sube=36, infla=.6), boca=26, oreja=(34, -8), cola=(-24, 0, 26, 0, 4, 0)); c = con(GUARDIA, cad=(0, -.75, .25), cadg=(7, 0, 0), lomo=(12, 0, 0), cab=(0, 3.0, 4.9), mira=(16, 0, 0), pies={}, alas=con(ALAS, sube=-6, infla=.8, abre=.9), boca=30, oreja=(30, 6), ceja=(20, 20)); return vivo(ks(t, (0, GUARDIA), (.35, a), (.98, b, 'd'), (1.22, suma(b, cad=(0, .05, 0))), (1.45, c, 'a'), (1.95, suma(c, cad=(0, .15, 0))), (3.0, GUARDIA)), t, 3)
@clip('Aletazo', 2.8, golpes=(1.25,))
def aletazo(t):
    a = con(GUARDIA, cad=(0, -.30, -.40), cadg=(-9, 0, 0), lomo=(-7, 0, 0), cab=(0, 5.6, 3.1), mira=(22, 0, 0), alas=dict(abre=1, sube=52, barre=-24, infla=-.2), oreja=(-10, 0)); b = con(GUARDIA, cad=(0, -.10, .10), cadg=(-14, 0, 0), lomo=(-4, 0, 0), cab=(0, 5.2, 3.7), mira=(12, 0, 0), alas=dict(abre=1, sube=2, barre=44, tuerce=-20, infla=1.1), boca=18, oreja=(28, 0)); c = con(b, alas=dict(abre=.95, sube=-20, barre=52, tuerce=-14, infla=.5)); return vivo(ks(t, (0, GUARDIA), (.85, a), (1.05, a), (1.28, b, 'l'), (1.48, c, 'd'), (1.8, c), (2.8, GUARDIA)), t, 2.8)
@clip('Embestida', 3.2, golpes=(1.55,))
def embestida(t):
    """Raspa el suelo, baja los cuernos y cruza la cumbre."""
    zz = lambda q: ks(q, (0, 0), (1.05, -.35), (2.0, 10.5, 'l'), (2.4, 11.6, 'd')) if q < 2.4 else 11.6; r = lambda q: (0, zz(q), 0); b = con(GUARDIA, cad=(0, -.40, 0), lomo=(8, 0, 0), base=(0, 0), cab=(0, 2.85, 5.0), mira=(42, 0, 0), oreja=(-14, 8), ceja=(20, 20), boca=2, alas=dict(abre=.15, sube=4, barre=-12), parp=(.35, .1)); e = entra(t, .1, .8)*(1 - entra(t, 2.3, 3.0)); P = mezcla(con(GUARDIA, raiz=(0, zz(t))), con(b, raiz=(0, zz(t))), e)
    if t < 1.05: k = .5 - .5*math.cos(TAU*max(0, t - .25)/.36) if .25 < t < .97 else 0; P['pies'] = {q: (px, pz + zz(t) - (.75*k if q == 'DD' else 0) + (.35*min(1, 5*k) if q == 'DD' else 0), 0, .22*k if q == 'DD' else 0, 18*k if q == 'DD' else 0) for q, (px, pz) in PIE0.items()}; return vivo(P, t, 3.2)
    if t < 2.4:
        G = galope(t - 1.05, lambda q: (0, zz(q + 1.05), 0), P); w = entra(t, 1.05, 1.24); G['pies'] = {q: tuple(x*(1 - w) + y*w for x, y in zip((PIE0[q][0], PIE0[q][1] + zz(1.05), 0, .30*math.sin(math.pi*w), 0), G['pies'][q])) for q in PIE0}; return G
    P['pies'] = {q: (px, pz + 11.6, 0, 0, 0) for q, (px, pz) in PIE0.items()}; return vivo(P, t, 3.2)
@clip('Picada', 4.2, golpes=(2.95,))
def picada(t):
    """Salta, se pierde arriba y cae con las cuatro patas donde quedó la marca."""
    zc = 6.5; a = con(GUARDIA, cad=(0, -.95, -.1), lomo=(6, 0, 0), alas=dict(abre=1, sube=48, infla=0)); h = ks(t, (0, 0), (.6, 0), (1.5, 9.0, 's'), (2.45, 10.5), (2.95, 0, 'a')); z = ks(t, (0, 0), (.7, 0), (2.4, zc)); fl = con(VUELA, alza=h, raiz=(0, z), vuelo=(ks(t, (.6, -24), (1.5, -8), (2.45, 10), (2.75, 34), (2.95, 4)), 0), alas=aleteo(t - .62, .62, 46, 10) if t < 2.4 else dict(abre=ks(t, (2.4, .9), (2.75, .55), (2.95, 1.0)), sube=ks(t, (2.4, 20), (2.75, 34), (2.95, 46)), infla=.5), mira=(ks(t, (.6, 0), (2.0, 34), (2.9, 40)), 0, 0), boca=12, cola=(ks(t, (.6, 8), (2.4, -10), (2.9, -24)), 0, 0, 0, 8, 0)); c = con(GUARDIA, raiz=(0, zc), cad=(0, -1.15, .1), lomo=(10, 0, 0), cab=(0, 2.7, 4.9), mira=(18, 0, 0), alas=con(ALAS, sube=-4, infla=1.0), boca=30, oreja=(30, 0), ceja=(20, 20)); fin_ = con(GUARDIA, raiz=(0, zc))
    if t < .62: return ks(t, (0, GUARDIA), (.45, a), (.62, con(a, cad=(0, -.8, 0), alas=dict(abre=1, sube=40, infla=.4))))
    if t < 2.95: return mezcla(con(a, raiz=(0, z)), fl, entra(t, .62, .80))
    return vivo(ks(t, (2.95, con(c, cad=(0, -.55, .1), alas=con(ALAS, sube=44, infla=.6))), (3.08, c, 'd'), (3.3, suma(c, cad=(0, .2, 0))), (4.2, fin_)), t, 4.2)
@clip('Bajo_la_garra', 3.8, golpes=(1.25,))
def bajo_garra(t):
    """El único agarre: lo aprieta un segundo contra el piso, lo mira y lo suelta."""
    a = con(GUARDIA, cad=(-.35, -.10, -.35), lomo=(-9, 4, -4), cab=(-.3, 5.5, 3.2), mira=(30, 0, 0), pies={'DD': (.75, 3.2, 0, 3.4, 30)}); b = con(GUARDIA, cad=(-.10, -.55, .35), lomo=(12, 2, 0), cab=(-.4, 4.1, 4.4), mira=(34, 0, 0), pies={'DD': (.15, 4.15, 0, .28, 6)}, ceja=(18, 18)); c = con(b, base=(8, 0), cab=(-.55, 3.05, 4.55), mira=(36, 8, 12), parp=(.30, .05), oreja=(24, 0), boca=6); return vivo(ks(t, (0, GUARDIA), (.80, a), (1.05, a), (1.25, b, 'a'), (1.8, c), (2.30, c), (2.7, con(b, pies={'DD': (.6, 3.0, 0, 1.0, 20)})), (3.8, GUARDIA)), t, 3.8)

# ------------------------------------------------------------------ ataques de esmeralda
TOMA_AIRE = con(GUARDIA, cad=(0, -.25, -.45), lomo=(-12, 0, 0), base=(50, 0), cab=(0, 5.9, 2.4), mira=(-8, 0, 0), boca=8, oreja=(-16, 6), alas=dict(abre=.7, sube=20, infla=.2), parp=(.35, .1))
SOPLA = con(GUARDIA, cad=(0, -.40, .25), lomo=(9, 0, 0), base=(18, 0), cab=(0, 4.1, 4.95), mira=(17, 0, 0), boca=46, lengua=(-6, 0), oreja=(34, 2), ceja=(16, 16), parp=(.35, .05), alas=con(ALAS, abre=.85, sube=20, barre=10))
@clip('Aliento', 4.2, golpes=(1.35, 2.75))
def aliento(t):
    y = ks(t, (1.25, 26), (2.85, -26)); s = con(SOPLA, mira=(17, y, 0), cab=(.030*y, 4.1, 4.9)); f = pulso(t, 1.3, 1.45, 2.7, 2.9); s = suma(s, cab=(.02*math.sin(t*70)*f, .03*math.sin(t*61)*f, 0)); return vivo(ks(t, (0, GUARDIA), (.95, TOMA_AIRE), (1.1, TOMA_AIRE), (1.32, s, 'd'), (2.85, s), (3.2, con(s, boca=10)), (4.2, GUARDIA)), t, 4.2)
@clip('Raices', 3.0, golpes=(1.15, 1.35, 1.55))
def raices(t): a = con(GUARDIA, cad=(.30, -.15, -.30), lomo=(-7, -6, 4), cab=(.3, 5.2, 3.4), mira=(24, 0, 0), pies={'DI': (-1.3, 2.4, 0, 2.6, 25)}); b = con(GUARDIA, cad=(.05, -.60, .30), lomo=(11, 0, -3), cab=(0, 3.5, 4.7), mira=(20, 0, 0), pies={'DI': (-1.05, 2.75, 0, 0, 0)}, boca=18, ceja=(20, 20), oreja=(28, 0)); return vivo(ks(t, (0, GUARDIA), (.75, a), (.92, a), (1.10, b, 'a'), (2.1, b), (3.0, GUARDIA)), t, 3)
@clip('Lluvia', 3.6, golpes=(1.75, 1.95, 2.15, 2.35))
def lluvia(t):
    a = con(GUARDIA, cad=(0, -.60, 0), lomo=(9, 0, 0), cab=(0, 3.2, 4.4), mira=(34, 0, 0), alas=dict(abre=.3, sube=-6), parp=(.6, .3)); f = pulso(t, .55, .7, 1.05, 1.2); b = suma(con(a, cad=(0, -.15, 0), lomo=(-6, 0, 0), cab=(0, 5.0, 3.6), mira=(10, 0, 0), alas=con(ALAS, sube=30)), lomo=(0, 9*math.sin(t*34), 0), cadg=(0, 5*math.sin(t*34 + 1), 0)) if f > 0 else con(a, cad=(0, -.15, 0), lomo=(-6, 0, 0), cab=(0, 5.0, 3.6), mira=(10, 0, 0), alas=con(ALAS, sube=30)); d = con(ERGUIDO, mira=(-12, 0, 0), cab=(0, 6.0, 3.0), alas=con(ALAS, sube=24)); return vivo(ks(t, (0, GUARDIA), (.50, a), (.72, b), (1.05, b), (1.5, d), (2.6, d), (3.6, GUARDIA)), t, 3.6)
@clip('Prisma', 4.0, golpes=(1.75, 2.6))
def prisma(t): s = con(SOPLA, mira=(20, 0, 0)); f = pulso(t, 1.5, 1.65, 2.7, 2.9); s = suma(s, cab=(.02*math.sin(t*70)*f, .03*math.sin(t*61)*f, 0)); p = con(GUARDIA, lomo=(8, 0, 0), cab=(0, 4.0, 4.6), mira=(30, 0, 0), oreja=(26, 0)); return vivo(ks(t, (0, GUARDIA), (.40, p), (.70, p), (1.2, TOMA_AIRE), (1.32, TOMA_AIRE), (1.55, s, 'd'), (2.8, s), (3.1, con(s, boca=8)), (4.0, GUARDIA)), t, 4)
@clip('Muralla', 3.4, golpes=(1.30, 1.62, 1.94))
def muralla(t): a = con(GUARDIA, cad=(0, -.70, -.2), lomo=(8, 0, 0), cab=(0, 2.7, 4.4), mira=(26, 0, 0), alas=dict(abre=1, sube=-24, infla=.2, barre=10)); b = con(GUARDIA, cad=(0, .05, 0), lomo=(-9, 0, 0), cab=(0, 6.1, 3.2), mira=(6, 0, 0), alas=dict(abre=1, sube=44, infla=.9, barre=10), boca=34, oreja=(34, -6)); return vivo(ks(t, (0, GUARDIA), (.80, a), (1.0, a), (1.32, b, 'd'), (2.3, suma(b, lomo=(3, 0, 0))), (3.4, GUARDIA)), t, 3.4)
@clip('Estrella', 4.6, golpes=(1.30, 3.6))
def estrella(t): w = con(ERGUIDO, cad=(0, -.05, 0), cab=(0, 6.2, 2.9), mira=(-14, 0, 0), alas=con(ALAS, sube=34 + 3*sen(t, 1.1), infla=.6), parp=(.85, .0), oreja=(26, -4), boca=8); a = con(GUARDIA, cad=(0, -.50, 0), cab=(0, 3.9, 4.2), mira=(30, 0, 0)); return vivo(ks(t, (0, GUARDIA), (.65, a), (1.25, w, 'd'), (3.6, w), (4.6, GUARDIA)), t, 4.6)
@clip('Reflejo', 3.8, golpes=(1.75, 2.55))
def reflejo(t): return zarpazo(max(0, min(2.6, t - .55))) if t < 3.15 else vivo(GUARDIA, t - .55, 2.6)
@clip('Corazon', 6.0, golpes=(4.0,))
def corazon(t):
    """Junta toda la luz de la cumbre en el pecho. Cuando revienta, sólo se salva quien está detrás de un cristal."""
    a = con(GUARDIA, cad=(0, -.95, -.1), lomo=(10, 0, 0), base=(-4, 0), cab=(0, 2.5, 4.2), mira=(52, 0, 0), alas=dict(abre=.75, sube=34, barre=40, cierra=.5, infla=.5), parp=(1, .6), oreja=(-14, 10)); q = pulso(t, 1.0, 3.6, 3.7, 3.8); a2 = suma(a, cab=(.03*math.sin(t*50)*q, .02*math.sin(t*63)*q, 0), lomo=(1.0*math.sin(t*57)*q, 0, 0)); b = con(GUARDIA, cad=(0, .15, -.1), cadg=(-12, 0, 0), lomo=(-20, 0, 0), base=(66, 0), cab=(0, 6.9, 1.7), mira=(-38, 0, 0), boca=52, alas=con(ALAS, sube=30, barre=-14, infla=1.0), oreja=(38, -8)); return vivo(ks(t, (0, GUARDIA), (1.0, a), (3.7, a2), (4.0, b, 'd'), (4.9, b), (6.0, GUARDIA)), t, 6)
@clip('Furia', 5.0, golpes=(2.1,))
def furia(t):
    """Media vida y alguien miró el huevo: se cruza delante, y todas sus heridas se encienden."""
    a = con(GUARDIA, cad=(0, -.55, -.2), cab=(0, 3.4, 4.6), mira=(16, 0, 0), alas=con(ALAS, abre=.9, sube=4, barre=16, infla=.6), boca=8, ceja=(22, 22), oreja=(-18, 4), parp=(.4, 0)); q = pulso(t, .8, 1.8, 1.9, 2.0); a = suma(a, cab=(.03*math.sin(t*52)*q, .02*math.sin(t*61)*q, 0)); b = con(GUARDIA, cad=(0, -.15, .15), lomo=(6, 0, 0), cab=(0, 5.0, 4.6), mira=(0, 0, 0), boca=54, lengua=(14, 0), ceja=(24, 24), parp=(.35, 0), alas=con(ALAS, sube=40, barre=12, infla=.8), oreja=(40, -10), cola=(-10, 0, 30, 0, 14, 0)); f = pulso(t, 2.05, 2.2, 3.8, 4.2); b = suma(b, cab=(.05*math.sin(t*61)*f, .06*math.sin(t*53)*f, 0), mira=(2*math.sin(t*57)*f, 3*math.sin(t*39)*f, 3*math.sin(t*43)*f), boca=3*math.sin(t*66)*f); return vivo(ks(t, (0, GUARDIA), (.5, a, 'd'), (1.85, a), (2.12, b, 'd'), (4.0, b), (5.0, GUARDIA)), t, 5)

# ------------------------------------------------------------------ el final
@clip('Muerte', 11.0)
def muerte(t):
    """No cae: vuelve al huevo, se enrosca alrededor, lo tapa con el ala y se hace montaña."""
    g = con(GUARDIA, cad=(0, -.75, -.1), cab=(.5, 3.3, 4.4), mira=(24, 10, 10), parp=(.6, .35), oreja=(-22, 22), alas=dict(abre=.30, sube=-16), boca=12, ceja=(-10, -10)); h = con(g, cab=(0, 3.6, 4.6), mira=(16, 0, 0), parp=(.4, .2), boca=2); ec = con(ECHADO, parp=(.45, .10), cab=(-2.95, 1.55, 3.35), mira=(10, -118, 4), oreja=(-10, 16), alas=dict(abre=0)); f = con(ec, cab=(-3.15, 1.05, 3.35), mira=(6, -128, 6), parp=(1.0, 1.0), oreja=(-26, 24)); return vivo(ks(t, (0, GUARDIA), (.25, con(suma(GUARDIA, cab=(.8, .4, -1.0), mira=(-20, 26, 24)), parp=(1, .6), boca=40, alas=dict(abre=.6, sube=0)), 'd'), (1.4, g), (3.0, h), (5.2, con(ec, mira=(14, -90, 0), parp=(.35, .1))), (7.0, ec), (8.6, f), (11.0, f)), t, 5.5, 1 - entra(t, 8.2, 9.6), 6*(1 - entra(t, 7, 9)))
