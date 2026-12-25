"""La vida de la Salamandra Malabarista cuando no pelea: cómo espera, cómo pasea arriba de su pelota, qué la alegra y qué la asusta.

Quién es: la reina del semáforo. Jura que nunca se le ha caído una bola. Hace la función completa aunque el público sea una piedra. Le tiene miedo a la
lluvia, le da hipo de fuego y quiere a Foquito como a un hijo: cuando se le apaga la luz, le presta una chispa.

T y las marcas van en corcheas (C8): seis son un compás. Casi todo parte y termina en el arcoíris, así un clip pega con cualquier otro.
"""
import math
import numpy as np
from malabarista_ataques import *
from malabarista_ataques import _cintas
from malabarista_fx import palabra_ as PAL_
from malabarista_clips import clip, MARCAS
from malabarista_cuerpo import _con
import malabarista_cuerpo as L

TR = ALTO_P - .040; PI = math.pi
def palabra_(n, t, t0, p, s=1.0, dura=.6, gy=0): return PAL_(n, t, t0, p, s*.70, dura, gy)          # aquí la cámara anda más cerca: palabras más chicas
def ojos(t, *K): v = ks(t, *K); return float(v[0]), float(v[1])
def cos_(t, T, f=0.0): return math.cos(TAU*(t/T + f))
CIELO = lambda k=0: lugar('raiz', (.12*math.sin(k*2.1), 7.5, .10*math.cos(k*1.7)), (0, 0, 0))
RECOGE = dict(pD=pata((.110, .320, .080), (.1, -.4, 1), (0, -.9, -.4), 'raiz'), pI=pata((-.110, .340, .040), (-.1, -.4, 1), (0, -.9, -.4), 'raiz'))
def salta(t, a, de=(0, TR, 0), d=.40, alto=.40):
    """Se agacha, vuela y cae parada en «a» (lo que dan so() o ab()) justo en el segundo t."""
    r = a['raiz']; m = ((de[0] + r[0])/2, max(de[1], r[1]) + alto, (de[2] + r[2])/2); p = {k: v for k, v in a.items() if k in ('pD', 'pI')}; g = {k: v for k, v in a.items() if k not in ('pD', 'pI', 'raiz')}
    return [(t - d, dict(cad=(0, -.10, 0), cadg=(16, 0, 0)), 's', .16), (t - d + .10, RECOGE, 'd', .10), (t - d*.46, dict(raiz=m, cad=(0, 0, 0), cadg=(2, 0, 0)), 'd', d*.54), (t, dict(raiz=r, **g), 'a', d*.46), (t, p, 'a', d*.34), (t + .02, dict(cad=(0, -.12, .02), cadg=(18, 0, 0)), 'a', .10), (t + .22, dict(cad=(0, -.01, 0), cadg=(4, 0, 0)), 's', .18)]
def en_lugar(t, T, vueltas, pasos, st=.6, alza=.045, abre=.94, z0=.02):
    """Sin avanzar: la pelota rueda hacia adelante y los pies la van empujando (el que apoya se va con ella, el otro vuelve por el aire)."""
    v = vueltas*TAU*RP/T; C = T/pasos; L_ = v*C*st; o = {'pelota': [(1.0, lugar('piso', (0, RP, 0), (360.0*vueltas*t/T, 0, 0)))]}; al_ = 0.0
    for l, g in LADO: a, b, gy = PISA[l]; u = (t/C + (0 if g > 0 else .5)) % 1.0; z, h = (-L_/2 + L_*u/st, 0.0) if u < st else ((lambda w: (L_/2 - L_*suave(w), alza*math.sin(PI*w)))((u - st)/(1 - st))); al_ += h; o['p' + l] = [(1.0, en_pelota(a*abre, lim(z + z0, -.17, .17), gy, y=h))]
    return o, al_
def cola_agarra(h=.66, inc=(0, 0, 0)):
    """El semáforo parado en la punta de la cola: lo toma a esa altura del palo."""
    def f(c): R, q = c.espacio('Cola9'); p = q(tuple(Ma.COLA[10])); t = c.q_t; G = rz(math.radians(3*math.sin(t*3.1) + inc[2])) @ rx(math.radians(inc[0] + 2.5*math.sin(t*2.3))) @ ry(.25); return p - G @ Y*h, G, 1.0
    return f
LADO_P = lambda x, y=0.0, z=.05: dict(mD=al('D', x, y, z, (.10, -1, .22), (-1, 0, .1), 'suave', (.9, -.2, -.6)), mI=al('I', x, y, z, (.10, -1, .22), (-1, 0, .1), 'suave', (.9, -.2, -.6)))
JARRA = al('I', .240, .650, .060, (-.5, -.4, .5), (-.7, 0, 0), 'agarra', (1, .1, -.5))

# ============================================================================== estar y moverse
@clip('Idle_loop', 24)
def _(M):
    T = 24*C8
    def ex(t, q):
        a = TAU*t/T; b = TAU*t/(3*C8); ro = .042*math.sin(2*a); c = (ro, 0); o = malabares(t, q); gu = pulso(t, 3.04, 3.12, 3.46, 3.58); lg = pulso(t, 1.25, 1.40, 2.15, 2.30)
        o.update({'pelota': [(1.0, pelota(ro, 0, (0, 0, -math.degrees(ro/RP))))], '+raiz': (ro, .008*math.cos(b), 0), 'pD': [(1.0, en_pelota(.082, .018 + .014*math.sin(2*a), 16, c))], 'pI': [(1.0, en_pelota(-.080, .058 - .014*math.sin(2*a), -14, c))], '+cadg': (0, 3*math.sin(a), -3.4*math.cos(2*a)), '+pec': (-1.0*math.sin(3*a), 0, 3.0*math.cos(2*a)), '+cab': (1.8*math.cos(b) - 5*lg, 9*pulso(t, .4, .9, 1.2, 1.7) - 10*pulso(t, 3.8, 4.3, 4.7, 5.2), 3*math.sin(2*a) + 9*gu),
                  'mira': ojos(t, (0, (0, 6)), (.55, (9, 10)), (1.25, (-9, 12)), (2.0, (3, 15)), (2.7, (0, -8)), (3.7, (0, -8)), (4.4, (-10, 11)), (T, (0, 6))), 'parp': (parpadeo(t, (.92, 2.52, 4.66)), max(gu, parpadeo(t, (.92, 2.52, 4.66)))), 'lengua': .65*lg, 'comis': (.8 + .3*gu, .8 + .5*gu), 'boca': 9 - 3*lg + 8*gu, 'cola': (.55 + .30*math.sin(2*a + .5), -1.0 + .6*math.sin(a)), '+aire': .8*math.sin(3*a)}); return o
    return dict(K=[(0, dict(c='normal'))], extra=ex, vive=0)

@clip('Camina_loop', 12)
def _(M):          # pasitos cortos: la pelota avanza y ella va hacia atrás para quedar siempre arriba. El semáforo se lo lleva la cola
    T = 12*C8; SC = cola_agarra(.70, (-5, 0, 0))
    def ex(t, q):
        a = TAU*t/T; b = 8*a; o = malabares(t, q); r, h = en_lugar(t, T, 2, 8, .60, .050); o.update(r)
        o.update({'semaforo': [(1.0, SC)], '+raiz': (.012*math.sin(b), .30*h - .006, .010*math.sin(a)), '+cad': (.010*math.sin(b), 0, 0), '+cadg': (3, 6*math.sin(b), 4*math.sin(b)), '+tw': -3*math.sin(b), '+pec': (1.5*math.cos(2*b), 0, -4*math.sin(b)), '+cab': (1.5*math.cos(2*b), 11*math.sin(a), -2*math.sin(b)), 'mira': (12*math.sin(a + .5), 2 + 5*math.cos(2*a)), 'cola': (1.35 + .10*math.sin(b), -.45 + .25*math.sin(a)), 'onda': .35, '+aire': .7*math.sin(3*a), 'parp': (parpadeo(t, (.8, 2.1)),)*2}); return o
    return dict(K=[(0, dict(c='orgullo', comis=(1, 1), boca=7, cola=(1.35, -.45)))], extra=ex, vive=0)

@clip('Corre_loop', 12)
def _(M):          # lleva el semáforo atravesado, como los equilibristas llevan la vara; las bolas la siguen en fila y Foquito va agarrado del sombrero
    T = 12*C8; SX = lambda h: (-.9, h, 1.0)
    def ex(t, q):
        a = TAU*t/T; b = 12*a; r, h = en_lugar(t, T, 5, 12, .44, .085, .98, .0); o = dict(r); lad = 9*math.sin(2*a)
        for i in range(5): f = 3*a - i*.62; o[f'bola{i}'] = [(1.0, bola_en(V(.24*math.sin(f), 1.46 + .11*math.cos(2*f), -.46 - .33*i), V(.5*math.cos(f), -.3*math.sin(2*f), 3.6)))]
        o['semaforo'] = [(1.0, lugar('raiz', (-.86, .800 - math.tan(math.radians(lad))*.86, .360), rz(math.radians(-90 + lad)) @ ry(.3)))]; o['foquito'] = [(1.0, lugar('raiz', (.060 + .015*math.sin(b), 1.460 + .02*math.sin(2*b), -.250), (74 + 8*math.sin(b), 0, 6*math.sin(2*a))))]
        o.update({'mD': [(1.0, mano(SX(1.08), 'Semaforo', (-.35, -.2, 1), (1, .1, .2), 'agarra', codo=(.9, -.6, -.2)))], 'mI': [(1.0, mano(SX(.58), 'Semaforo', (-.35, -.2, 1), (1, .1, .2), 'agarra', codo=(-.9, -.6, -.2)))], '+raiz': (0, .34*h, 0), '+cad': (.012*math.sin(b), 0, 0), '+cadg': (0, 5*math.sin(b), 3*math.sin(b) + 3*math.sin(2*a)), '+pec': (1.5*math.cos(2*b), 0, -3*math.sin(b) - 2*math.sin(2*a)), '+cab': (1.5*math.cos(2*b), 0, -4*math.sin(2*a)), 'luz': 1.0 if (t/C8) % 2 < 1 else 2.0, 'cola': (.9, .5*math.sin(3*a)), 'fo': (0, 6*math.sin(2*b), 0, 0), 'parp': (parpadeo(t, (1.3,)),)*2}); return o
    return dict(K=[(0, dict(c='furia', boca=20, comis=(.8, .8), cadg=(18, 0, 0), pec=(14, 0, 0), cin=(6, 0, 0), cab=(-20, 0, 0), mira=(0, -2), viento=1.5, alea=1.5, fofel=1, fobra=.8))], extra=ex, vive=0)

# ============================================================================== llega gente
@clip('Te_vio', 18, (3, 5, 9))
def _(M):          # ve público: todo se le queda quieto en el aire, no lo puede creer... ¡FUNCIÓN!
    v, al_, fu = M; Q0 = (v, fu); PU = dict(mD=al('D', .150, 1.040, .360, (-.2, .9, .2), (-1, 0, -.2), 'puno', (1, -.6, -.2)), mI=al('I', .150, 1.040, .360, (-.2, .9, .2), (-1, 0, -.2), 'puno', (1, -.6, -.2)))
    K = une_k([(0, dict(c='normal')), (v - .10, dict(c='normal'))], [(v + .04, dict(c='sorpresa', boca=16, cab=(-6, 0, 0), mira=(0, -8)), 'd', .08), (v + .34, dict(c='alerta', boca=3, cad=(0, -.03, .06), cadg=(16, 0, 0), pec=(6, 0, 0), cab=(-12, 0, 13)), 's', .18), (al_ - .06, dict(cab=(-12, 0, -13)), 's', .2), (al_ + .06, dict(c='ilusion', boca=20, comis=(1, 1), cad=(0, .02, 0), cadg=(0, 0, 0), pec=(-4, 0, 0), cab=(-10, 0, 0), **PU), 's', .14)],
              *[[(al_ + .16 + .13*i, dict(cad=(0, (-.045, .025)[i % 2], 0), cab=(-10, 0, 6*(-1)**(i//2))), 's', .12)] for i in range(4)], [(fu - .12, dict(cad=(0, -.10, 0), cadg=(14, 0, 0), cab=(4, 0, 0), boca=4)), (fu + .04, dict(c='emocion', cad=(0, .03, 0), cadg=(-8, 0, 0), pec=(-12, 0, 0), cab=(-20, 0, 0), boca=34, comis=(1, 1)), 'a', .13), (fu + .62, dict(cad=(0, 0, 0), cadg=(4, 0, 0), pec=(-4, 0, 0), cab=(-10, 0, 0))), (fu + .95, dict(boca=12, c='orgullo'))], [(3.55, dict(c='normal', boca=9, comis=(.8, .8), mira=(0, 6), cab=(-8, 0, 0), pec=(-2, 0, 0), cadg=(6, 0, 0), cad=(0, -.010, -.010)))],
              [(v, dict(luz=1), 'p', .004), (fu, dict(luz=2), 'p', .004)], [(fu + .22*i, dict(luz=(0, 1, 2)[i % 3]), 'p', .004) for i in range(1, 7)], [(3.42, dict(luz=0), 'p', .004)], [(fu - .02, dict(bombin=None)), (fu + .16, dict(bombin=lugar('Cabeza', tuple(BOM + V(0, .20, 0)), (0, 0, 14))), 'd', .16), (fu + .34, dict(bombin=None), 'a', .16)])
    def ex(t, q):
        o = malabares(t, q, quieto=Q0); te = t if t < v else (v if t < fu else t - (fu - v)); mD, mI, O = arcoiris(te); w = 1 - pulso(t, al_ - .10, al_ + .06, fu - .26, fu - .06); o['mD'], o['mI'] = _con(w, mD, q['mD']), _con(w, mI, q['mI']); return o
    return dict(K=K, extra=ex, fx=lambda t, C: une(palabra_('FxAlerta', t, v, (.02, 2.55, .2), 1.2, .55, gy=0), palabra_('FxFuncion', t, fu, (-.05, 2.62, .3), 1.2, 1.25, gy=0), papel(t, fu + .02, (0, 2.3, .2), 1.3, 20), onda('quemado', t, fu, 0, 0, 1.6, .5), chispas(t, fu, fu + .5, (0, 2.1, .1), 8, 1.0)))

@clip('Saludo', 18, (4, 6))
def _(M):          # «respetable público»: sombrero arriba, tres vueltas y una venia; Foquito la copia
    fin = 3.72; MA = lambda c: (c.espacio('ManoD')[1]((0, .015, .05)), c.espacio('ManoD')[0] @ rx(-1.2) @ rz(.2), 1.0); VU = lambda f: al('D', .330 + .11*math.sin(f), 1.400 + .09*math.cos(f), .110, (.1 + .4*math.sin(f), 1, .1), (0, -.1, 1), 'agarra', (1, 0, -.2))
    K = une_k([(0, dict(c='feliz', comis=(1, 1)))], [(.42, dict(mD=al('D', .150, 1.330, .150, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0)), mI=JARRA), 's', .22), (.46, dict(bombin=None)), (.58, dict(bombin=MA), 's', .10), (.80, dict(c='emocion', boca=22), 's', .2)], *[[(.86 + .135*i, dict(mD=VU(PI/2*i), cad=(.03*math.sin(PI/2*i), 0, 0), cadg=(0, 0, -4*math.sin(PI/2*i)), cab=(-6, 0, 7*math.sin(PI/2*i))), 'l', .135)] for i in range(10)],
              [(2.42, dict(mD=al('D', .070, .830, .330, (-.8, 0, .3), (.1, .2, -1), 'agarra', (1, -.3, -.2)), mI=al('I', .430, .880, -.060, (.8, .1, -.4), (0, .4, 1), 'abierta', (.8, -.1, -.5)), cadg=(30, 0, 0), pec=(26, 0, 0), cin=(8, 0, 0), cab=(10, 0, 0), cad=(0, -.05, -.05), c='sereno', boca=0), 's', .30), (2.86, dict(cadg=(30, 0, 0), mD=al('D', .070, .830, .330, (-.8, 0, .3), (.1, .2, -1), 'agarra', (1, -.3, -.2)), mI=al('I', .430, .880, -.060, (.8, .1, -.4), (0, .4, 1), 'abierta', (.8, -.1, -.5)))), (3.16, dict(cadg=(4, 0, 0), pec=(-4, 0, 0), cin=(0, 0, 0), cab=(-6, 0, 0), cad=(0, 0, 0), mD=al('D', .150, 1.340, .110, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0)), c='feliz'), 's', .28), (3.18, dict(bombin=MA)), (3.28, dict(bombin=None), 's', .10)], VUELVE(fin - .08, .32, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)), [q for i in range(5) for q in ((.92 + .27*i, dict(fobra=1, fo=(.03, 0, 0, 10)), 's', .13), (1.05 + .27*i, dict(fobra=.6, fo=(0, 0, 0, -10)), 's', .13))], [(2.42, dict(fo=(0, 24, 0, 0), fobra=0, fofel=1), 's', .28), (2.86, dict(fo=(0, 24, 0, 0))), (3.16, dict(fo=(0, 0, 0, 0)), 's', .28)])
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.20, fin)]), fx=lambda t, C: une(rubor(t, 2.4, 3.6), papel(t, .84, (.2, 2.3, .2), .9, 10)))

# ============================================================================== lo que hace cuando no hay nadie
@clip('Torre_de_bolas', 30, (5, 6, 7, 8, 9, 11, 17))
def _(M):          # las cinco bolas en la nariz, una arriba de otra, y Foquito de adorno. ¡Achís!
    ac = M[6]; fin = 6.10; NZ = cara_(0, 9, .004); foc = M[5]
    def hoja(k):          # dónde va la bola k: la torre se cimbra más mientras más alta
        def f(c):
            t = c.q_t; b = c.espacio('Cabeza')[1](NZ); n = sum(1 for m_ in M[:5] if t >= m_) + 1.5*(t >= foc); w = (.010 + .0035*n)*(1 + .8*lim((t - foc)/1.0)); y = RB*(1 + 1.93*k); s_ = (k + .5)**1.35; q = pulso(t, ac - .55, ac - .30, ac - .1, ac); return b + V(w*s_*math.sin(t*4.1 - k*.35), y, w*s_*.7*math.cos(t*3.3 - k*.3) - .02*q*s_), rz(-w*3*math.cos(t*4.1 - k*.35)), 1.0
        return f
    SUBE = lambda k: lugar('raiz', ((-1)**k*(.35 + .10*k), 4.6 + .4*k, -.2), (0, 0, 0))
    K = une_k([(0, dict(c='concentra'))], [(.62, dict(c='concentra', cab=(-52, 0, 0), mira=(0, 22), pec=(-8, 0, 0), mD=al('D', .440, .960, .100, (1, .2, .2), (0, -1, 0), 'abierta', (.7, -.4, -.4)), mI=al('I', .440, .960, .100, (1, .2, .2), (0, -1, 0), 'abierta', (.7, -.4, -.4)), boca=4, lengua=.7, luz=1), 's', .34)],
              *[[(M[k] - .44, {f'bola{k}': CIELO(k)}, 'p', .004), (M[k], {f'bola{k}': hoja(k)}, 'a', .40), (ac, {f'bola{k}': hoja(k)}), (ac + .44, {f'bola{k}': SUBE(k)}, 'd', .44), (ac + .46, {f'bola{k}': NADA}, 'p', .005), (M[k] + .05, dict(cad=(.012*(-1)**k, -.050, 0)), 'd', .05), (M[k] + .17, dict(cad=(0, -.012, 0)), 's', .10)] for k in range(5)],
              *[[(foc + .30*i, dict(mD=al('D', .440, .960 + .11*(-1)**i, .100, (1, .2*(-1)**i, .2), (0, -1, 0), 'abierta', (.7, -.4, -.4)), mI=al('I', .440, .960 - .11*(-1)**i, .100, (1, -.2*(-1)**i, .2), (0, -1, 0), 'abierta', (.7, -.4, -.4)), cad=(.035*(-1)**i, -.012, 0), cadg=(2, 0, -5*(-1)**i)), 's', .26)] for i in range(4)],
              # le pica la nariz: toma aire... aire... y estornuda
              [(ac - .62, dict(c='sorpresa', lengua=0, boca=2, luz=1)), (ac - .46, dict(c='asco', cach=(1.1, 1.1))), (ac - .16, dict(c='equis', boca=26, aire=2.6, pec=(-18, 0, 0), cin=(-6, 0, 0), cab=(-58, 0, 0), cach=(1, 1)), 's', .28), (ac + .04, dict(boca=34, aire=0, pec=(20, 0, 0), cin=(8, 0, 0), cad=(0, -.10, .05), cadg=(20, 0, 0), cab=(10, 0, 0), c='dolor', luz=2), 'a', .09), (ac + .06, dict(mD=al('D', .130, 1.000, .440, (-.5, .8, .1), (0, 0, -1), 'abierta', (1, -.6, -.1)), mI=al('I', .130, 1.000, .440, (-.5, .8, .1), (0, 0, -1), 'abierta', (1, -.6, -.1))), 'a', .10), (ac + .40, dict(c='sorpresa', boca=6, cadg=(4, 0, 0), pec=(-2, 0, 0), cin=(3, 0, 0), cad=(0, 0, 0), cab=(-36, 0, 0), mira=(0, 18), luz=0), 's', .24), (ac + 1.0, dict(c='verguenza', cab=(2, 0, 8), mira=(10, 0), mD=al('D', .050, 1.075, .400, (-1, .2, 0), (0, .1, -1), 'apunta', (1, -.6, 0)), mI=JARRA), 's', .30)], *[[(ac + 1.12 + .11*i, dict(mD=al('D', .050 + .03*(-1)**i, 1.080, .400, (-1, .2, 0), (0, .1, -1), 'apunta', (1, -.6, 0))), 's', .1)] for i in range(5)], VUELVE(fin - .10, .36, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)),
              foq((M[4], dict(foquito=lugar('raiz', (.55, 1.75, .20), (0, -30, 0)))), (foc, dict(foquito=lambda c: (hoja(4)(c)[0] + V(0, RB*.9 + .075, 0), giro(0, 0, 5*math.sin(c.q_t*5)), 1.0), fobra=1, fofel=1, alea=.2), 's', .34), (ac - .3, dict(fobra=1, fofel=1)), (ac, dict(foquito=lambda c: (hoja(4)(c)[0] + V(0, RB*.9 + .075, 0), giro(0, 0, 0), 1.0))), (ac + .40, dict(foquito=lugar('raiz', (.85, 3.1, -.3), (0, 700, 300)), fofel=0, fopar=0), 'd', .40), (ac + 1.25, dict(foquito=lugar('raiz', (.52, 1.42, .20), (0, 1040, 0)), alea=1), 's', .80), (fin - .3, dict(foquito=lugar('raiz', (.52, 1.42, .20), (0, 1070, 0)), fobra=0)), (fin - .28, dict(foquito=FOQ_LADO), 'p', .004)))
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.16, fin)], propias={k: (M[k] - .44, ac + .46) for k in range(5)}), fx=lambda t, C: une(*[chispas(t, M[k], M[k] + .3, lambda t, k=k: C[0].pos[f'Bola{k}'], 5, .6, i0=k) if M[k] <= t < M[k] + .3 else {} for k in range(5)], palabra_('FxAchis', t, ac + .02, (0, 2.05, .75), 1.25, .8, gy=0), golpe(2, t, ac + .02, tuple(BOCA_(C[0])), .9, gy=0), *[estalla(k % 3, t, ac + .30 + .12*k, ((-1)**k*(.30 + .10*k), 3.2 + .28*k, -.1), 1.0, ('quemado', 'elevado', 'curada', 'aturdido', 'cegado')[k], piso=False, gy=0, an=k, picado=4) if t >= ac + .30 + .12*k else {} for k in range(3)], rubor(t, ac + .9, fin - .3)))
BOCA_ = lambda c: c.espacio('Cabeza')[1]((0, 1.085, .335))

@clip('Se_le_cae', 30, (3, 4.6, 5.6, 6.3, 18, 21))
def _(M):          # nunca se le ha caído una bola. Nunca.
    cae, b1, b2, b3, bar, vue = M; j = 1; PF = V(-.62, RB, -.52)          # queda al lado del semáforo, cerca de la cola
    def camino(c):
        t = c.q_t; P = ((cae, camino.a, 0), (b1, V(-.46, RB, .30), .0), (b2, V(-.62, RB, .22), .34), (b3, V(-.70, RB, .12), .12), (b3 + .5, V(-.72, RB, .02), 0))
        for (t0, a, _), (t1, b, h) in zip(P, P[1:]):
            if t < t1: u = lim((t - t0)/(t1 - t0)); y = a[1] + (b[1] - a[1])*u**2 if h == 0 and t0 == cae else a[1] + (b[1] - a[1])*u + 4*h*u*(1 - u); p = a + (b - a)*u; return V(p[0], max(RB, y), p[2]), I3, 1.0
        return P[-1][1], I3, 1.0
    def pide(c):          # la cola la barre hacia atrás y la devuelve al arcoíris
        t = c.q_t; a = V(-.72, RB, .02); e = c.espacio('Cola9')[1](tuple(Ma.COLA[10])); u = suave(lim((t - bar)/.45)); return a + (V(e[0], max(RB, e[1]), e[2]) - a)*u, I3, 1.0
    I_ = j if j < FOQ else j + 1; q0 = arcoiris(cae - 1e-4)[2][I_][0]; camino.a = V(q0[0], q0[1] + TR, q0[2]); vf = vue + 4*C8
    def regresa(c): t = c.q_t; u = lim((t - vue)/(vf - vue)); a = regresa.a if u > 0 else c.espacio('Cola9')[1](tuple(Ma.COLA[10])); regresa.a = a; b = arcoiris(vf)[2][I_][0] + V(0, TR, 0); return a + (b - a)*u + Y*4*1.25*u*(1 - u), I3, 1.0
    regresa.a = V(0, 1, -1)
    K = une_k([(0, dict(c='orgullo', cab=(-6, 0, 0), mira=(0, 12)))], [(cae, {f'bola{j}': camino}, 'p', .003), (bar, {f'bola{j}': pide}, 'p', .003), (vue, {f'bola{j}': regresa}, 'p', .003)], [(cae + .06, dict(mira=(-12, 0))), (b1 - .10, dict(c='sorpresa', mira=(-20, -14), cab=(6, -16, 0), boca=12), 's', .16), (b2, dict(c='susto', boca=6)), (b3 + .10, dict(mira=(-22, -18)))],
              # mira a un lado, al otro... silba
              [(1.95, dict(c='nervio', cab=(-6, 26, 0), mira=(20, 0), boca=2, comis=(-.5, -.5)), 's', .18), (2.40, dict(cab=(-6, -28, 0), mira=(-20, 0)), 's', .20), (2.80, dict(cab=(-12, 10, 10), mira=(16, 20), c='aburrido', boca=5, comis=(-.9, -.9), cach=(1.1, 1.1)), 's', .22), (4.0, dict(cab=(-12, 14, -8))), (bar + .1, dict(cola=(-1.5, 2.6), onda=.1), 's', .50), (bar + .36, dict(cola=(-1.35, 2.2))), (vue - .10, dict(cola=(-.6, .8))), (vue + .14, dict(cola=(2.3, .2)), 'a', .20), (vue + .6, dict(cola=(.55, -1.0), onda=1.0), 's', .4), (vue + .10, dict(c='astuto', comis=(1, .4), cach=(1, 1), mira=(0, 14), cab=(-8, 0, 0)), 's', .2), (vf, dict(c='orgullo', cad=(0, -.03, 0)), 's', .12), (6.0, dict(c='normal', comis=(.8, .8), mira=(0, 6), boca=9, cab=(-8, 0, 0), cad=(0, -.010, -.010)), 's', .3)])
    def ex(t, q):
        o = malabares(t, q, propias={j: (cae, vf)})
        if cae - .01 < t < vf: o['fofel'] = 0.0; o['focab'] = (18, 0, 0) if t < 2.8 else (0, 0, 0)
        return o
    return dict(K=K, extra=ex, fx=lambda t, C: une(*[palabra_(f'FxTic{k}', t, b, (-.46 - .10*k, .42, .32), 1.0, .32, gy=0) for k, b in enumerate((b1, b2, b3))], humo(t, b1, (-.46, .05, .30), .6, 3), melodia(t, 2.85, 4.9, (-.05, 1.95, .35), r=.35, alto=.6), sudor(t, 1.6, 2.8, 'D')))

@clip('Pasa_el_sombrero', 42, (4, 9, 20, 24, 33, 37))
def _(M):          # termina la función y pasa el sombrero. Nadie le da nada... Foquito sí
    ba, pi, cl, be, vu, sb = M; fin = 8.98; RU = Rueda([(0, (0, 0)), (ba - .30, (0, 0)), (ba + .45, (.66, -.38), 'd'), (sb - .85, (.66, -.38)), (sb - .10, (0, 0), 's'), (10, (0, 0))]); FR = ab(0, .30, 0)
    SOM = lambda x, y, z, g=(196, 0, 0): lugar('raiz', (x, y, z), g); PIDE = dict(mD=al('D', .165, .800, .400, (-.75, -.10, .65), (-.45, 1, -.1), 'suave', (1, -.5, -.3)), mI=al('I', .165, .800, .400, (-.75, -.10, .65), (-.45, 1, -.1), 'suave', (1, -.5, -.3)))
    BO = lugar('ManoD', (-.020, .030, .040), (60, 0, 0), 1.9); FL_ = lugar('raiz', (.46, 1.30, .46), (0, 226, 0))
    K = une_k([(0, dict(c='feliz', pelota=RU))], salta(ba, FR, alto=.34), [(.30, dict(cola=(.5, 1.0))), (1.10, dict(mD=al('D', .150, 1.330, .150, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0)), mI=al('I', .150, 1.330, .150, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0))), 's', .24), (1.14, dict(bombin=None)), (1.50, dict(bombin=SOM(0, .915, .455)), 's', .34), (1.52, dict(PIDE, c='ilusion', cadg=(8, 0, 0), pec=(12, 0, 0), cin=(6, 0, 0), cab=(6, 0, 9), mira=(0, 6), boca=11, comis=(1, 1)), 's', .34)],
              # lo ofrece a un lado y al otro; nada
              [(pi, dict(bombin=SOM(-.13, .915, .43, (196, -14, 0)), tw=-16, cab=(4, -16, 8), mira=(-10, 4)), 's', .30), (pi, dict(mD=al('D', .040, .800, .390, (-.75, -.10, .65), (-.45, 1, -.1), 'suave', (1, -.5, -.3)), mI=al('I', .295, .800, .370, (-.75, -.10, .65), (-.45, 1, -.1), 'suave', (1, -.5, -.3))), 's', .30), (pi + .55, dict(bombin=SOM(.13, .915, .43, (196, 14, 0)), tw=16, cab=(4, 16, -8), mira=(10, 4), mD=al('D', .295, .800, .370, (-.75, -.10, .65), (-.45, 1, -.1), 'suave', (1, -.5, -.3)), mI=al('I', .040, .800, .390, (-.75, -.10, .65), (-.45, 1, -.1), 'suave', (1, -.5, -.3))), 's', .36), (pi + 1.05, dict(PIDE, bombin=SOM(0, .900, .43), tw=0, cab=(26, 0, 0), mira=(0, -14), c='alerta', boca=2), 's', .30), (pi + 1.55, dict(c='triste', comis=(-.8, -.8), cab=(30, 0, 6), pec=(18, 0, 0), cad=(0, -.03, 0), cola=(-.8, .3)), 's', .30)],
              # clin: un botón
              [(cl - .30, dict(foquito=FL_), 's', .40), (cl - .26, dict(boton=lugar('Foquito', (.62, 1.80, .30), (70, 0, 0), 2.0)), 'p', .004), (cl - .16, dict(boton=lugar('Foquito', (.62, 1.80, .30), (70, 0, 0), 2.0))), (cl, dict(boton=lugar('raiz', (.02, .935, .44), (0, 90, 0), 1.9)), 'a', .15), (cl + .03, dict(boton=NADA), 'p', .004), (cl - .3, dict(fobra=.6, focab=(20, 0, 0))), (cl + .05, dict(c='sorpresa', cab=(20, 0, 0), comis=(.4, .4), cad=(0, .01, 0), pec=(8, 0, 0), cola=(1.2, 0), boca=8), 'd', .10), (cl + .42, dict(mD=al('D', .045, .900, .430, (-.3, -.9, .5), (-1, 0, 0), 'pinza', (1, -.2, -.2))), 's', .22), (cl + .44, dict(boton=BO), 'p', .004), (cl + .72, dict(mD=al('D', .110, 1.120, .400, (-.3, .9, .1), (-.2, 0, -1), 'pinza', (1, -.7, -.1)), cab=(8, 10, 8), mira=(8, -8), c='emocion', boca=10, comis=(1, 1), bombin=SOM(-.06, .885, .43)), 's', .28)],
              # lo besa, lo guarda en la cinta y abraza a Foquito con la mejilla
              [(be, dict(mD=al('D', .045, 1.090, .410, (-.6, .8, 0), (0, 0, -1), 'pinza', (1, -.7, -.1)), c='sereno', boca=0, comis=(1, 1), cab=(10, 0, 0)), 's', .24), (be + .45, dict(bombin=SOM(-.04, 1.33, .06, (0, 0, 0)), mI=al('I', .170, 1.330, .110, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0))), 's', .36), (be + .50, dict(mD=al('D', .160, 1.370, .130, (-.5, .3, -.3), (-.3, -.4, -.9), 'pinza', (1, .1, 0))), 's', .30), (be + .52, dict(bombin=None), 's', .08), (be + .60, dict(boton=lugar('Cabeza', (.075, 1.352, .115), (78, 28, 0))), 's', .14), (be + 1.0, dict(foquito=lugar('Cabeza', (.24, 1.12, .20), (0, 200, 0)), fobra=1, fofel=1, alea=.2, focab=(0, 0, 0)), 's', .40), (be + 1.05, dict(c='feliz', cab=(4, 6, -16), mD=al('D', .285, 1.090, .180, (-.4, .9, .2), (-1, 0, 0), 'suave', (1, -.6, -.2)), mI=al('I', .100, .900, .300, (-.7, .4, .2), (0, 0, -1), 'plana', (1, -.5, -.1)), pec=(0, 0, 0), cadg=(3, 0, 0), cin=(2, 0, 0)), 's', .32), (vu - .2, dict(cab=(4, 6, -12))), (vu + .1, dict(foquito=FOQ_LADO, alea=1, fobra=.2, c='orgullo', cab=(-4, 0, 0), mD=PALMA_D, mI=PALMA_I, cola=(.55, -1.0)), 's', .34)], salta(sb, so(), de=(0, 0, .30), alto=.24), [(sb + .02, dict(boton=lugar('Cabeza', (.075, 1.352, .115), (78, 28, 0)))), (fin, dict(boton=NADA), 'p', .004)], VUELVE(fin - .10, .30, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)))
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.16, fin)]), fx=lambda t, C: une(palabra_('FxClin', t, cl, (.62, 1.02, .75), 1.2, .7, gy=0), chispas(t, cl, cl + .35, (0, 1.0, .78), 6, .6), corazones_(t, be + .05, (0, 1.75, .45), 1.4), corazones_(t, be + 1.1, (.1, 1.75, .45), 1.4), rubor(t, cl + .8, vu), aro(1, t, cl, (0, .95, .78), (.05, .40), .4, (90, 0, 0))))

@clip('Foquito_se_apaga', 42, (4, 11, 21, 25, 34))
def _(M):          # a Foquito se le acaba la luz y llora; ella le presta una chispa de su propio fuego
    ap, pal, ch, lu, be = M; fin = 8.98; EN = lambda y=.045, g=0, gx=0: (lambda c: (c.espacio('ManoI')[1]((0, 0, 0)) + Y*y, giro(gx, g, 0), 1.0)); CUNA = al('I', .165, .835, .430, (-.7, .2, .7), (0, 1, .1), 'suave', (.9, -.7, -.4))
    LUZ = [(ap - .5 + .11*i, dict(foluz=(.15, 1.0)[i % 2]), 'p', .004) for i in range(5)] + [(ap + .02, dict(foluz=0), 'p', .004)]
    K = une_k([(0, dict(c='normal'))], LUZ, [(ap - .30, dict(foquito=lugar('raiz', (.34, 1.62, .34), (0, 0, 0)), alea=1.2), 's', .3), (ap + .02, dict(fofel=0, fopar=.35)), (ap + .10, dict(c='alerta', mira=(10, 10), cab=(-10, 14, 0), boca=6), 's', .14), (ap + .62, dict(foquito=EN(.05), alea=.3, focab=(10, 0, 0)), 'a', .44), (ap + .55, dict(mI=CUNA, mD=al('D', .200, .815, .400, (-.4, .5, .6), (-.6, .4, 0), 'suave', (.9, -.7, -.4)), c='susto', boca=10, cab=(16, -4, 0), mira=(-4, -14)), 's', .34), (ap + .8, dict(alea=0, fobra=0, fopar=.75, focab=(30, 0, 0)))],
              # llora; ella le seca la cara con un dedo
              [(pal - .30, dict(c='triste', boca=2, comis=(-.9, -.9), cab=(18, -6, 12), pec=(6, 0, 0), cola=(-.3, .2)), 's', .30), (pal, dict(mD=al('D', .000, .940, .490, (-.9, .1, .2), (0, -.4, -1), 'apunta', (1, -.5, -.2))), 's', .30), (pal + .28, dict(mD=al('D', .032, .930, .500, (-.9, .1, .2), (0, -.4, -1), 'apunta', (1, -.5, -.2)))), (pal + .56, dict(mD=al('D', .000, .940, .490, (-.9, .1, .2), (0, -.4, -1), 'apunta', (1, -.5, -.2)))), (pal + .85, dict(mD=al('D', .032, .930, .500, (-.9, .1, .2), (0, -.4, -1), 'apunta', (1, -.5, -.2)))), (pal + 1.1, dict(c='concentra', boca=0, comis=(.2, .2), cab=(6, 12, 0), mira=(12, 6)), 's', .24)],
              # se saca una chispa de la punta de un cuerno y se la pone en la cola
              [(pal + 1.45, dict(mD=al('D', .150, 1.330, .060, (-.5, .7, .1), (-.5, -.5, 0), 'pinza', (1, .1, 0))), 's', .28), (pal + 1.62, dict(clava1=lugar('ManoD', (0, .03, .05), (0, 0, 0), .002)), 'p', .004), (ch - .30, dict(mD=al('D', .230, 1.060, .420, (-.4, .6, .5), (-.5, 0, -.5), 'pinza', (1, -.5, -.2)), c='serio', mira=(6, -6), cab=(10, 4, 0)), 's', .30), (ch, dict(mD=al('D', .005, .870, .500, (-1, -.1, .1), (0, -.4, -1), 'pinza', (1, -.5, -.2)), cab=(18, -4, 8), mira=(-4, -14)), 's', .28), (ch + .1, dict(clava1=CARCAJ[1]), 'p', .004), (lu - .30, dict(foluz=0)), (lu - .24, dict(foluz=.6), 'p', .004), (lu - .16, dict(foluz=.1), 'p', .004), (lu - .08, dict(foluz=.9), 'p', .004), (lu - .02, dict(foluz=.2), 'p', .004), (lu + .02, dict(foluz=2.0, fopar=0, fofel=1, fobra=1, focab=(-10, 0, 0)), 'p', .004), (lu + .06, dict(c='ilusion', boca=18, comis=(1, 1), cab=(-2, 0, 0), pec=(-2, 0, 0), cola=(.8, -.6)), 'd', .12)],
              # vuela de contento alrededor y le da un beso en la nariz
              [(lu + .30, dict(foquito=lambda c: (lambda u: (c.espacio('raiz')[1]((.62*math.sin(TAU*u), 1.35 + .35*math.sin(TAU*u*1.5), .12 + .50*math.cos(TAU*u))), giro(10, math.degrees(TAU*u) + 90, 14), 1.0))((c.q_t - lu)/1.10), alea=1.6), 's', .26), (lu + .34, dict(mI=al('I', .250, .860, .340, (-.2, .3, 1), (-.4, 1, 0), 'abierta', (.8, -.7, -.3)), mD=al('D', .250, .860, .340, (-.2, .3, 1), (-.4, 1, 0), 'abierta', (.8, -.7, -.3))), 's', .2), (be - .42, dict(foquito=lambda c: (lambda u: (c.espacio('raiz')[1]((.62*math.sin(TAU*u), 1.35 + .35*math.sin(TAU*u*1.5), .12 + .50*math.cos(TAU*u))), giro(10, math.degrees(TAU*u) + 90, 14), 1.0))((c.q_t - lu)/1.10))), (be, dict(foquito=lugar('Cabeza', (0, 1.175, .47), (6, 180, 0)), alea=1.0), 's', .40), (be, dict(c='tierno', mira=(0, 4), boca=4, cab=(0, 0, 0)), 's', .2), (be + .10, dict(foquito=lugar('Cabeza', (0, 1.160, .415), (16, 180, 0)))), (be + .22, dict(c='feliz', cab=(-4, 0, 10))), (be + .50, dict(foquito=lugar('Cabeza', (0, 1.175, .47), (6, 180, 0))))], VUELVE(fin - .10, .34, c='normal', comis=(.8, .8), mira=(0, 6)), [(fin - .5, dict(foquito=lugar('raiz', (.40, 1.50, .30), (0, 90, 0)), foluz=1), 's', .4), (fin - .1, dict(foquito=FOQ_LADO, fobra=0), 's', .3)])
    ex = lambda t, q: malabares(t, q, [(.10, fin)])
    def fx(t, C):
        o = une(humo(t, ap, tuple(C[0].pos['Foquito'] + V(0, -.02, -.1)) if t < ap + .1 else (.3, 2.0, .1), .5, 3), palabra_('FxPuf', t, ap, (.55, 2.20, .4), .9, .5, gy=0), corazones_(t, be + .10, (0, 2.10, .5), 1.4), rubor(t, be, fin - .3))
        if ap + 1.0 < t < ch - .2:          # lágrimas de luciérnaga: caen de su cara a la palma
            for i in range(2): v = ((t - ap)*1.3 + i*.5) % 1.0; p = C[0].espacio('Foquito')[1]((.62 + .030*(1 if i else -1), 1.865 - .18*v, .262)); o[f'FxGota{i}'] = dict(p=p, s=.75*(1 - v**4))
        if pal + 1.55 < t < lu: p = C[0].espacio('ManoD')[1]((0, .035, .075)); k = lim((t - pal - 1.55)/.15)*(1 - lim((t - lu + .25)/.25)); o.update(llama_(29, t, tuple(p - Y*.01), .62*k)); o.update(chispas(t, pal + 1.58, pal + 1.9, tuple(p), 5, .5))
        if t >= lu: o.update(estalla(1, t, lu, tuple(C[0].pos['Foquito']) if t < lu + .05 else (-.16, 1.44, .36), .55, 'curada', piso=False, gy=0, picado=6))
        return o
    return dict(K=K, extra=ex, fx=fx)

@clip('Hipo_de_fuego', 30, (4, 7, 10, 12.5, 17, 20))
def _(M):          # le da hipo, y a ella el hipo le sale con llamas. Foquito la asusta y se le pasa
    h = M[:4]; bu, res = M[4:]; fin = 6.10; TAPA = dict(mD=al('D', .060, 1.060, .400, (-.7, .6, 0), (0, .1, -1), 'plana', (1, -.6, -.1)), mI=al('I', .060, 1.030, .410, (-.7, .6, 0), (0, .1, -1), 'plana', (1, -.6, -.1)))
    K = une_k([(0, dict(c='normal'))], *[[(q - .10, dict(cad=(0, -.03, 0), boca=2)), (q + .02, dict(cad=(0, .055, 0), c='sorpresa', boca=26, cab=(-14, 0, 6*(-1)**i), pec=(-10, 0, 0), aire=1.6), 'd', .05), (q + .16, dict(cad=(0, -.03, 0), c='verguenza' if i % 2 else 'nervio', boca=3, cab=(0, 0, 0), pec=(0, 0, 0), aire=.3), 's', .12)] for i, q in enumerate(h)], [(h[0] + .30, dict(TAPA), 's', .2), (h[1] + .26, dict(TAPA)), (h[2] + .22, dict(TAPA, c='esfuerzo', cach=(1.5, 1.5), boca=0)), (h[3] - .04, dict(cach=(1.6, 1.6))), (h[3] + .02, dict(cach=(1, 1)), 'd', .05), (h[3] + .24, dict(c='triste', comis=(-.7, -.7), mD=al('D', .270, .860, .320, (0, -.1, 1), (-.4, .9, 0), 'suave', (.8, -.7, -.3)), mI=al('I', .270, .860, .320, (0, -.1, 1), (-.4, .9, 0), 'suave', (.8, -.7, -.3)), cab=(12, 0, 0)), 's', .22)],
              # ¡bu!
              [(bu, dict(c='triste', mira=(0, -8))), (bu + .06, dict(c='susto', boca=30, raiz=(0, TR + .30, -.05), cad=(0, .02, 0), cab=(-12, 0, 0), pec=(-8, 0, 0), mD=al('D', .420, 1.330, .040, (.4, 1, 0), (0, 0, 1), 'abierta', (1, .1, -.2)), mI=al('I', .420, 1.330, .040, (.4, 1, 0), (0, 0, 1), 'abierta', (1, .1, -.2)), **RECOGE), 'd', .10), (bu + .36, dict(so(), cad=(0, -.11, 0), cadg=(14, 0, 0)), 'a', .16), (bu + .56, dict(cad=(0, 0, 0), cadg=(2, 0, 0), pec=(0, 0, 0), cab=(-4, 0, 0), boca=6, c='alerta', mD=al('D', .060, .900, .300, (-.8, .4, .1), (0, 0, -1), 'plana', (1, -.5, -.1)), mI=al('I', .230, .820, .300, (-.2, 0, 1), (-.5, 0, 0), 'suave', (1, -.5, -.3))), 's', .20), (res - .1, dict(mira=(0, -12))), (res + .1, dict(c='ilusion', mira=(8, 8), cab=(-4, 12, 4), comis=(1, 1), boca=14), 's', .2), (res + .55, dict(mD=al('D', .370, 1.150, .260, (0, 1, .1), (-1, 0, 0), 'pulgar', (1, -.4, -.2)), c='feliz'), 's', .22)], VUELVE(fin - .08, .34, c='normal', comis=(.8, .8), mira=(0, 6)),
              foq((h[1], dict(focab=(0, -20, 0))), (h[3] + .3, dict(foquito=lugar('raiz', (.52, 1.10, -.30), (0, 30, 0)), focab=(0, 0, 0)), 's', .4), (bu - .30, dict(foquito=lugar('raiz', (.42, .95, .30), (0, 0, 0))), 's', .3), (bu, dict(foquito=lugar('raiz', (.02, 1.32, .72), (0, 180, 0), 1.7), fobra=1, fofel=0, alea=1.6), 'a', .14), (bu + .30, dict(foquito=lugar('raiz', (.02, 1.32, .72), (0, 180, 0), 1.7))), (bu + .55, dict(foquito=lugar('raiz', (.40, 1.42, .40), (0, 40, 0)), fofel=1, alea=1), 's', .24), (fin - .2, dict(foquito=FOQ_LADO, fobra=0), 's', .3)))
    def fx(t, C):
        b = BOCA_(C[0]); o = une(*[une(palabra_('FxHic', t, q, (.42*(-1)**i, 2.30 + .05*i, .4), 1.0, .42, gy=0), golpe(i, t, q, tuple(b + V(0, .02, .10)), .55, gy=0)) if q <= t < q + .6 else {} for i, q in enumerate(h)], palabra_('FxBu', t, bu, (.45, 2.35, .7), 1.2, .6, gy=0), sudor(t, h[2], bu, 'D'), lagrimas(t, h[3] + .3, bu, .6), corazones_(t, res + .6, (0, 2.3, .2), 1.2, 3))
        for i, q in enumerate(h):
            u = (t - q)/.34
            if 0 <= u < 1: f = 1.0 + .35*i; [o.update({f'FxSoplo{(i*5 + j) % 18}': dict(p=b + V(.05*math.sin(j*2.4), .03*j*u, .06 + (.10 + .13*j)*u*f), g=(200*t, 90*j, 0), s=max(.002, (.5 + 1.1*u)*f*(1 - u**2)))}) for j in range(5)]
        return o
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.52, fin)]), fx=fx)

@clip('Se_pinta', 30, (4, 8, 14, 20))
def _(M):          # antes de salir se retoca la estrella de la mejilla; el espejo no le miente
    sa, pi, li, gu = M; fin = 6.10; ESP = al('I', .330, 1.000, .400, (.1, .9, .2), (-.5, 0, -.7), 'agarra', (1, -.6, -.3)); EJ = lugar('ManoI', (0, .0, .0), (0, 0, 0)); LU = lambda x, y, z: al('D', x, y, z, (-.7, .5, -.2), (-.5, -.2, -.8), 'pinza', (1, -.4, -.1))
    esp = lambda c: (c.espacio('ManoI')[1]((0, .01, 0)), lleva(Y, uni(V(-.06, 1, .10))) @ ry(math.radians(146)), 1.45); pin = lambda c: (c.espacio('ManoD')[1]((0, .01, .035)), lleva(Y, uni(c.espacio('Cabeza')[1]((.155, 1.130, .215)) - c.espacio('ManoD')[1]((0, .01, .035)))), 1.25)
    TOQ = [(.205, 1.085, .325), (.222, 1.115, .312), (.200, 1.130, .330), (.192, 1.098, .338), (.218, 1.090, .318)]
    K = une_k([(0, dict(c='coqueta'))], [(sa - .20, dict(mI=al('I', .230, .640, .030, (-.4, -.9, 0), (-1, 0, 0), 'agarra', (1, 0, -.5)), mD=al('D', .230, .640, .030, (-.4, -.9, 0), (-1, 0, 0), 'agarra', (1, 0, -.5))), 's', .26), (sa - .16, dict(espejo=esp, pincel=pin), 'p', .004), (sa + .16, dict(mI=ESP, mD=LU(.310, 1.060, .350), cab=(6, -24, 0), mira=(-12, -8)), 's', .30), (sa + .55, dict(cab=(4, -26, 12), c='serio', mira=(-12, -8))), (pi - .20, dict(cab=(4, -26, -8), c='astuto', mira=(-12, -8)))],
              *[[(pi + .22*i, dict(mD=LU(*TOQ[i % 5]), cab=(4 + (i % 2)*2, -22, 6), c='concentra', mira=(-12, -8), lengua=.7, boca=4), 's', .16)] for i in range(6)],
              # el guiño y el brillo
              [(li, dict(mD=al('D', .350, 1.100, .280, (0, 1, .3), (-1, 0, 0), 'pinza', (1, -.4, -.2)), c='coqueta', lengua=0, boca=0, comis=(1, 1), mira=(-12, -6), cab=(-2, -20, 14)), 's', .24), (li + .45, dict(cab=(-2, -20, -12), mira=(-12, -6)), 's', .28), (li + .80, dict(parp=(0, 1), comis=(1, 1.3), boca=6), 's', .08), (li + 1.10, dict(parp=(0, 0)), 's', .10), (gu, dict(mI=al('I', .400, 1.000, .240, (.3, .9, .2), (-.3, 0, 1), 'agarra', (1, -.5, -.3)), c='fama', cab=(-8, 0, 0), mira=(0, 0), pec=(-6, 0, 0), mD=al('D', .370, 1.250, .150, (.4, 1, .1), (0, 0, 1), 'abierta', (1, -.1, -.2)), boca=16), 's', .28), (gu + .62, dict(c='fama')), (gu + .90, dict(mI=al('I', .230, .640, .030, (-.4, -.9, 0), (-1, 0, 0), 'agarra', (1, 0, -.5)), mD=al('D', .230, .640, .030, (-.4, -.9, 0), (-1, 0, 0), 'agarra', (1, 0, -.5)), c='orgullo', boca=4), 's', .26), (gu + .92, dict(espejo=NADA, pincel=NADA), 'p', .004)], VUELVE(fin - .06, .32, c='normal', comis=(.8, .8), mira=(0, 6)), foq((sa + .3, dict(foquito=lugar('raiz', (-.36, 1.42, .34), (0, -50, 0)), foluz=1.6), 's', .4), (li, dict(foquito=lugar('raiz', (-.36, 1.42, .34), (0, -50, 0)))), (gu, dict(fobra=1, fofel=1)), (gu + .8, dict(foquito=lugar('raiz', (-.36, 1.42, .34), (0, -50, 0)), foluz=1)), (gu + 1.0, dict(fobra=0, foquito=FOQ_LADO), 's', .5)))
    def fx(t, C): p = C[0].espacio('Cabeza')[1]((.150, 1.130, .230)); return une(chispas(t, li + .8, li + 1.2, tuple(p), 6, .5), aro(0, t, li + .82, tuple(p + V(0, 0, .05)), (.02, .22), .35, (0, 40, 0)), palabra_('FxClin', t, li + .82, (.40, 2.12, .35), .9, .5, gy=0), melodia(t, sa + .3, li, (0, 2.1, .2), r=.3, alto=.5), estalla(0, t, gu, (0, 1.75, -.25), 1.3, 'aturdido', piso=False, gy=0, picado=8))
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.16, fin)]), fx=fx)

@clip('Publico_de_piedras', 42, (3, 9, 15, 19, 21, 23, 28, 36))
def _(M):          # tres piedras en primera fila. No aplauden... si nadie las ayuda
    ba, ve, es, t1, t2, t3, be, sb = M; fin = 8.98; RU = Rueda([(0, (0, 0)), (ba - .30, (0, 0)), (ba + .45, (.70, -.30), 'd'), (sb - .85, (.70, -.30)), (sb - .10, (0, 0), 's'), (10, (0, 0))]); FR = ab(0, .10, 0); SITIO = ((-.66, 1.42, 156), (.02, 1.66, 180), (.70, 1.44, 205))
    def piedra(i):
        x, z, g = SITIO[i]; gol = (t1, t2, t3)
        def f(c):
            t = c.q_t; y = sum(.09*math.sin(PI*lim((t - q)/.18)) for q in gol if q <= t < q + .18); la = sum(14*math.sin(PI*2*lim((t - q)/.36))*math.exp(-3*(t - q)) for q in gol if q <= t < q + .36); return V(x, y, z), ry(math.radians(g)) @ rz(math.radians(la*(-1)**i)), 1.45
        return f
    OREJA = al('D', .190, 1.190, .060, (-.2, .9, .3), (-.4, 0, 1), 'plana', (1, .1, -.2))
    K = une_k([(0, dict(c='feliz', pelota=RU, **{f'piedra{i}': piedra(i) for i in range(3)}))], salta(ba, FR, alto=.36), [(ba + .5, dict(mD=al('D', .460, 1.240, .100, (.8, .6, .2), (0, .3, 1), 'abierta', (.8, -.3, -.3)), mI=al('I', .460, 1.240, .100, (.8, .6, .2), (0, .3, 1), 'abierta', (.8, -.3, -.3)), c='emocion', boca=20, pec=(-8, 0, 0), cab=(-10, 0, 0)), 's', .30), (ve - .35, dict(cab=(-10, 0, 0))), (ve, dict(mD=al('D', .060, .840, .300, (-.8, .1, .2), (0, 0, -1), 'plana', (1, -.3, -.2)), mI=al('I', .420, .900, -.080, (.8, .1, -.4), (0, .4, 1), 'abierta', (.8, -.1, -.5)), cadg=(28, 0, 0), pec=(26, 0, 0), cin=(8, 0, 0), cab=(14, 0, 0), c='sereno', boca=0), 's', .32), (ve + .45, dict(cadg=(28, 0, 0))), (ve + .75, dict(cadg=(3, 0, 0), pec=(-2, 0, 0), cin=(2, 0, 0), cab=(-2, 0, 0), c='ilusion', comis=(1, 1)), 's', .28)],
              # silencio. Pone la oreja...
              [(es - .30, dict(mD=OREJA, mI=JARRA, cad=(.03, 0, .04), cadg=(8, 0, -5), pec=(6, 0, 0), cab=(4, 26, 10), mira=(-12, 0), c='alerta', boca=2), 's', .30), (es + .25, dict(c='triste', comis=(-.6, -.6))), (es + .45, dict(c='astuto', mira=(12, -4), comis=(1, .2)), 's', .18), (t1 - .36, dict(cola=(1.6, 2.4), onda=.1), 's', .40)],
              # la cola golpea el piso y las piedras saltan: toc, toc, toc
              *[[(q - .14, dict(cola=(1.5, 2.6)), 's', .14), (q, dict(cola=(-1.9, 2.4)), 'a', .10)] for q in (t1, t2, t3)], [(t3 + .36, dict(cola=(.6, -.4), onda=1), 's', .34), (t1 + .12, dict(c='sorpresa', mira=(0, -4), cab=(-4, 0, 0), boca=12, mD=al('D', .060, .880, .300, (-.6, .6, 0), (0, 0, -1), 'plana', (1, -.5, -.1)), cadg=(2, 0, 0), cad=(0, .01, 0)), 's', .14), (t2 + .12, dict(c='ilusion', mI=al('I', .060, .900, .320, (-.6, .6, 0), (0, 0, -1), 'plana', (1, -.5, -.1)), cab=(-4, 0, 8), boca=16)), (t3 + .30, dict(c='emocion', cab=(4, 0, -8)))],
              [(be - .20, dict(mD=al('D', .040, 1.070, .400, (-.5, .8, 0), (0, 0, -1), 'plana', (1, -.6, -.1)), c='sereno', boca=0), 's', .24), (be + .12, dict(mD=al('D', .330, 1.050, .420, (.3, .5, 1), (0, 1, 0), 'abierta', (1, -.6, -.2)), c='feliz', boca=12, comis=(1, 1), cadg=(8, 0, 0)), 'd', .20), (be + .50, dict(mD=al('D', .040, 1.070, .400, (-.5, .8, 0), (0, 0, -1), 'plana', (1, -.6, -.1)), c='sereno', boca=0), 's', .24), (be + .80, dict(mD=al('D', .330, 1.050, .420, (.3, .5, 1), (0, 1, 0), 'abierta', (1, -.6, -.2)), c='feliz', boca=12), 'd', .20), (be + 1.15, dict(mD=PALMA_D, mI=PALMA_I, c='orgullo', cadg=(3, 0, 0), cola=(.55, -1.0)), 's', .3)], salta(sb, so(), de=(0, 0, .10), alto=.24), VUELVE(fin - .10, .30, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)),
              foq((ba, dict(foquito=lugar('mundo', (-.95, .92, 1.10), (0, 150, 0))), 's', .5), (t1 - .1, dict(foquito=lugar('mundo', (-.95, .92, 1.10), (0, 150, 0)))), (sb - .2, dict(foquito=FOQ_LADO, fobra=0), 's', .6)), [q for i in range(9) for q in ((t1 + .05 + .16*i, dict(fobra=1, fofel=1), 's', .07), (t1 + .13 + .16*i, dict(fobra=.4), 's', .07))])
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.10, fin)]), fx=lambda t, C: une(*[une(palabra_(f'FxTic{2 if k == 2 else k}', t, q, (-.45 + .4*k, .75, 1.35), 1.35, .34, gy=20), humo(t, q, ((-.62, .02, .66)[k], .03, 1.42), .7, 3, 3*k)) if q <= t < q + .95 else {} for k, q in enumerate((t1, t2, t3))], corazones_(t, be + .12, (.15, 1.30, .75), 1.4), claps(t, t1 + .1, be - .1, (-.95, 1.15, 1.1), .30, 4), rubor(t, t3, sb - .4)))

@clip('Baila_loop', 24)
def _(M):          # una cueca, que va en seis por ocho como sus malabares: pañuelo arriba, media vuelta para allá y para acá, y zapateo
    T = 24*C8; PA_ = pelota(1.02, -.80, (0, 0, 24))
    def ex(t, q):
        a = TAU*t/T; b = TAU*t/(6*C8); c = TAU*t/(3*C8); x, z = .20*math.sin(a), .10*math.sin(2*a); yaw = 34*math.sin(a + .9); za = pulso(t, 2.70, 2.85, 5.05, 5.25); z8 = t/C8; R = ry(math.radians(yaw)); o = {}
        for l, g in LADO: f = (z8*(1 + za) + (0 if g > 0 else .5)*(1 if za > .5 else 1)) % 1.0 if za > .5 else ((z8/1.5 + (0 if g > 0 else .5)) % 1.0); al_ = (.055 if za > .5 else .075)*max(0.0, math.sin(TAU*f)); v = R @ V(g*.110, 0, .02 + g*.03*math.sin(c)); o['p' + l] = [(1.0, pie(x + v[0], z + v[2], yaw + g*14, 16*max(0.0, math.sin(TAU*f + .6)), y=al_))]
        an = b*1.0; o['mD'] = [(1.0, mano((.400 + .06*math.sin(an), 1.300 + .035*math.cos(an), .080 + .05*math.cos(an)), 'raiz', (.1 + .3*math.sin(an), 1, .1), (-.2, 0, 1), 'pinza', codo=(1, .1, -.2)))]; o['mI'] = [(1.0, JARRA_I)]
        o['panuelo'] = [(1.0, lambda c_, an=an: (c_.espacio('ManoD')[1]((0, .035, .045)), rz(math.radians(24*math.cos(an))) @ rx(math.radians(-18 + 14*math.sin(an))) @ ry(an*.5), 1.35))]
        for i in range(5): f = TAU*(i/5) + a*3; o[f'bola{i}'] = [(1.0, bola_en(V(.92*math.cos(f), 1.62 + .16*math.sin(f*2 + b), .92*math.sin(f)) , V(-math.sin(f)*1.6, .2, math.cos(f)*1.6), en='mundo'))]
        fo = -a*2 + 1.0; o['foquito'] = [(1.0, lugar('mundo', (.52*math.cos(fo), 1.72 + .05*math.sin(c), .52*math.sin(fo) + .1), (0, -math.degrees(fo) + 90, 12*math.sin(c))))]; o['fobra'] = .6 + .4*math.sin(c)
        o.update(raiz=(x, .014*abs(math.sin(c)), z), gir=(0, yaw, 0), **{'+cad': (.030*math.sin(c), -.020 - .012*za*abs(math.sin(c*2)), 0), '+cadg': (0, 8*math.sin(b), 6*math.sin(c)), '+pec': (0, 0, -5*math.sin(c)), '+cab': (2*math.cos(c), -10*math.sin(b), 5*math.sin(b)), 'cola': (.9 + .4*math.sin(b), 1.1*math.sin(b + .5)), 'luz': float(int(t/(2*C8)) % 3), 'mira': (8*math.sin(b), 4), 'feliz': (za, za), 'boca': 14 + 6*math.sin(c), '+aire': .7*math.sin(3*a)}); return o
    return dict(K=[(0, dict(c='coqueta', comis=(1, 1), pelota=PA_, semaforo=lugar('piso', (-.86, 0, -.62), (0, 16, 0)), fofel=1, cadg=(3, 0, 0), cin=(2, 0, 0)))], extra=ex, vive=0, fx=lambda t, C: melodia(t, -.1, T + 9, (0, 2.0, .1), r=.75, alto=.55, vel=6/T))
JARRA_I = ref('I', mano((.255, .640, .055), 'raiz', (-.5, -.4, .5), (-.7, 0, 0), 'puno', codo=(1, .1, -.5)))

@clip('Llueve', 36, (4, 8, 11, 26))
def _(M):          # una gota en la nariz. Otra gota apaga una bola. ¡Las bolas, no! Todos abajo del sombrero
    g1, g2, co, pa = M; fin = 7.64; j = 0; PARAGUA = lambda c: (c.espacio('raiz')[1]((-.02, 1.315 + .012*math.sin(c.q_t*7), .10)), c.espacio('raiz')[0] @ rx(.06*math.sin(c.q_t*5)) @ rz(.06*math.cos(c.q_t*4)), 3.0)
    HU = ab(0, .06, 0); RU = lambda i: lugar('Pecho', ((.125, -.125, .062, -.062, 0)[i], (.735, .735, .630, .630, .800)[i], (.235, .235, .275, .275, .275)[i]), (0, 0, 0)); NZ = cara_(0, 9, .010)
    K = une_k([(0, dict(c='normal'))], [(g1, dict(c='sorpresa', cab=(4, 0, 0), mira=((14, 0), (-14, 0)), boca=2), 'd', .08), (g1 + .40, dict(mira=((14, 0), (-14, 0)))), (g1 + .62, dict(c='nervio', cab=(-34, 0, 0), mira=(0, 20), boca=6), 's', .22), (g2 + .04, dict(c='susto', boca=26, cab=(-10, 0, 0), mira=(8, 10)), 'd', .10)],
              # agarra todas las bolas contra la guata y se agacha con el sombrero crecido de paraguas
              [(co - .04, dict(mD=al('D', .115, .690, .355, (-.9, .1, .1), (0, 0, -1), 'suave', (1, -.5, -.2), en='Pecho'), mI=al('I', .115, .600, .365, (-.9, .1, .1), (0, 0, -1), 'suave', (1, -.5, -.2), en='Pecho')), 's', .26)], *[[(co - .06 + .04*i, {f'bola{i}': RU(i)}, 'a', .26), (pa, {f'bola{i}': RU(i)}), (pa + .60, {f'bola{i}': CIELO(i)}, 'd', .55), (pa + .62, {f'bola{i}': NADA}, 'p', .004)] for i in range(5)],
              [(co + .02, dict(bombin=None)), (co + .26, dict(bombin=PARAGUA), 's', .20), (co + .20, dict(cad=(0, -.13, .02), cadg=(24, 0, 0), pec=(16, 0, 0), cab=(4, 0, 0), c='miedo', boca=5, comis=(-1, -1), mira=(0, 14), cola=(.2, 1.6), foquito=lugar('raiz', (.20, 1.03, .34), (0, 160, 0)), fobra=0, alea=.2, fofel=0, fopar=.3, lla=.55, luz=1), 's', .26)], [(co + .55 + .30*i, dict(cab=(4, 14*(-1)**i, 0), mira=(12*(-1)**i, 12), cad=(.012*(-1)**i, -.13, .02)), 's', .26) for i in range(8)],
              # para. Saca una mano, después la otra
              [(pa - .55, dict(mD=al('D', .420, .960, .400, (.3, .1, 1), (0, 1, 0), 'abierta', (.8, -.7, -.3)), c='alerta', cab=(-10, 16, 0), mira=(10, 18), boca=2), 's', .26), (pa - .10, dict(mD=al('D', .420, .960, .400, (.3, .1, 1), (0, 1, 0), 'abierta', (.8, -.7, -.3)))), (pa, dict(bombin=PARAGUA)), (pa + .30, dict(bombin=None), 's', .24), (pa + .16, dict(c='ilusion', cad=(0, -.01, 0), cadg=(4, 0, 0), pec=(-4, 0, 0), cab=(-10, 0, 0), boca=14, comis=(1, 1), lla=1.0, luz=0, foquito=FOQ_LADO, alea=1, fopar=0, fofel=1), 's', .28), (pa + .30, dict(mD=al('D', .420, 1.260, .100, (.4, 1, .1), (0, .2, 1), 'abierta', (1, -.1, -.2)), mI=al('I', .420, 1.260, .100, (.4, 1, .1), (0, .2, 1), 'abierta', (1, -.1, -.2))), 's', .26)], VUELVE(fin - .10, .34, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)))
    ex = lambda t, q: malabares(t, q, [(co - .30, fin)], propias={k: (co - .28 + .04*k, pa + .62) for k in range(5)})
    def fx(t, C):
        o = une(palabra_('FxPlic', t, g1, (.30, 2.15, .5), 1.0, .42, gy=0), palabra_('FxPsss', t, g2, (-.42, 2.40, .4), 1.0, .55, gy=0), humo(t, g2, (.40, 2.0, .2), .9, 5, 4, .8, .4, .15, True), sudor(t, g2 + .2, co + .4, 'D'))
        n = C[0].espacio('Cabeza')[1](NZ)
        if g1 - .30 < t < g1 + .55: o['FxGota0'] = dict(p=n + Y*(2.2*lim((g1 - t)/.30)**1.0 if t < g1 else .010), s=(2.2, 2.6, 2.2) if t < g1 else (2.6, 1.6, 2.6))
        k = pulso(t, co - .1, co + .1, pa - .7, pa - .3)
        if k > .03:
            for i in range(1, 6): v = (t*1.9 + i*.21) % 1.0; a = i*2.5 + int(t*1.9 + i*.21)*1.7; r = .20 + .42*((i*.37 + int(t*1.9 + i*.21)*.61) % 1); o[f'FxGota{i}'] = dict(p=(math.cos(a)*r, 3.4 - 1.55*v if r < .42 else 3.4 - 3.3*v, .12 + math.sin(a)*r), s=(2.0*k, 3.6*k, 2.0*k))
        return o
    return dict(K=K, extra=ex, fx=fx)

@clip('Aburrida', 30, (4, 15, 19))
def _(M):          # no pasa nadie. Sentada en la pelota, tira una bola con una sola mano y suspira un anillo de humo
    se, su, gi = M; fin = 6.10; SEN = dict(raiz=(0, .105, -.02), gir=(0, 0, 0), cad=(0, 0, 0), cadg=(8, 0, 0), cin=(8, 0, 0), pec=(14, 0, 0), tw=0); PS = lambda f: dict(pD=pata((.130, .215 + .035*math.sin(f), .300 + .06*math.sin(f)), (.15, -.25, 1), (0, -1, -.2), 'raiz', rod=(.35, .8, .6)), pI=pata((-.130, .215 - .035*math.sin(f), .300 - .06*math.sin(f)), (-.15, -.25, 1), (0, -1, -.2), 'raiz', rod=(-.35, .8, .6)))
    CO = al('I', .110, .985, .330, (-.25, 1, .1), (-.2, 0, -1), 'puno', (1, -1, .1)); TM = lambda u: al('D', .300, .720 + .05*u, .330, (0, .1, 1), (0, 1, 0), 'suave', (.8, -.8, -.3))
    def sola(c): t = c.q_t; b = c.espacio('ManoD')[1]((0, 0, 0)); u = (t/(3*C8)) % 1.0; return V(b[0], b[1] + RB + .01 + (4*.62*(u - .12)/.88*(1 - (u - .12)/.88) if u > .12 else 0), b[2]), I3, 1.0
    K = une_k([(0, dict(c='aburrido'))], [(se - .34, dict(cad=(0, -.08, 0), cadg=(12, 0, 0))), (se, dict(SEN, **PS(0)), 's', .32), (se + .06, dict(cad=(0, -.03, 0)), 'a', .08), (se + .20, dict(cad=(0, 0, 0)))], *[[(se + .40 + .32*i, PS(PI/2*(i + 1)), 's', .30)] for i in range(12)], [(se + .30, dict(mI=CO, mD=TM(0), cab=(8, -6, 10), mira=(-12, 0), boca=0, comis=(-.4, -.4)), 's', .30), (se + .30, dict(bola0=sola), 'p', .004)], *[[(3*C8*k + .02, dict(mD=TM(1)), 'd', .10), (3*C8*k + .22, dict(mD=TM(0)), 's', .2)] for k in range(3, 7)], [(2.2, dict(mira=(12, 4))), (2.9, dict(mira=(-12, 2)))],
              [(su - .45, dict(aire=2.2, c='sereno', cab=(-6, 0, 6), pec=(6, 0, 0)), 's', .34), (su, dict(aire=0, boca=12, comis=(-.2, -.2), c='aburrido', cab=(2, 0, 4), pec=(16, 0, 0), cad=(0, -.02, 0)), 's', .24), (gi, dict(c='alerta', mira=(0, 14), boca=4, cab=(-10, 0, 0)), 's', .2), (gi + .5, dict(c='ilusion', comis=(1, 1), boca=10), 's', .2), (4.85, dict(bola0=sola)), (4.87, dict(bola0=NADA), 'p', .004)], [(5.05, dict(mI=PALMA_I, mD=PALMA_D, cadg=(20, 0, 0), pec=(8, 0, 0)), 's', .2)], [(5.42, dict(so(), cad=(0, -.10, 0), cadg=(12, 0, 0)), 's', .34)], VUELVE(fin - .16, .36, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)),
              foq((1.4, dict(foquito=lugar('raiz', (.36, 1.42, .26), (0, -20, 0)))), (gi - .2, dict(foquito=lugar('raiz', (.36, 1.42, .26), (0, -20, 0)))), (gi + .30, dict(foquito=lambda c: (anillo(c.q_t, su, c)[0], giro(-60, 180, 0), 1.0), fobra=1, fofel=1), 's', .34), (gi + .85, dict(foquito=lugar('raiz', (-.40, 1.62, .50), (0, 60, 0))), 's', .40), (fin - .1, dict(foquito=FOQ_LADO, fobra=0), 's', .5)))
    def anillo(t, t0, c): u = t - t0; return c.espacio('raiz')[1]((0, 1.14 + .30*u, .46 + .22*u)), .10 + .09*u
    def fx(t, C):
        o = {}; u = t - su
        if 0 <= u < 1.7:
            p, r = anillo(t, su, C[0]); n = 10
            for i in range(10): a = TAU*i/10 + t*.6; o[f'FxHumo{i}'] = dict(p=p + V(math.cos(a)*r, math.sin(a)*r*.9, .02*math.sin(a*3)), g=(40*i, 60*t, 0), s=(.30 + .16*u)*lim(u/.12)*(1 - lim((u - 1.0)/.7)**1.5))
        return o
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.10, fin)], propias={0: (se + .30, 4.87)}), fx=fx)

@clip('Rabieta', 24, (3, 6, 7, 8, 9, 10, 15))
def _(M):          # ¡que NO se me cayó ninguna! Patalea, el semáforo se pone rojo y Foquito se esconde
    e, *pt, ca = M; fin = 4.98; PU = lambda y: dict(mD=al('D', .330, y, .100, (0, -.9, .3), (-1, 0, 0), 'puno', (1, -.1, -.5)), mI=al('I', .330, y, .100, (0, -.9, .3), (-1, 0, 0), 'puno', (1, -.1, -.5)))
    K = une_k([(0, dict(c='serio'))], [(e, dict(c='enojo', cab=(6, 0, 0), boca=2, comis=(-.8, -.8), cach=(1.3, 1.3), luz=1, **PU(.72)), 's', .22), (pt[0] - .20, dict(c='furia', aire=2.0, cadg=(-4, 0, 0), pec=(-10, 0, 0)), 's', .24), (pt[0], dict(luz=2, boca=30, cach=(1, 1), cab=(-6, 0, 0), aire=.4), 'a', .10)], *[[(q - .10, {('pD' if i % 2 == 0 else 'pI'): en_pelota(.082*(1 if i % 2 == 0 else -1), .05, 14*(1 if i % 2 == 0 else -1), y=.13), 'cad': (.03*(-1)**i, .02, 0)}, 'd', .08), (q, dict({('pD' if i % 2 == 0 else 'pI'): en_pelota(.082*(1 if i % 2 == 0 else -1), .04, 14*(1 if i % 2 == 0 else -1))}, cad=(-.02*(-1)**i, -.07, .02), cab=(-6, 14*(-1)**i, 10*(-1)**i), **PU((.62, .92)[i % 2])), 'a', .08), (q + .05, dict(bote=.82), 'l', .04), (q + .16, dict(bote=1.0), 's', .10)] for i, q in enumerate(pt)],
              # se le pasa: mira si alguien la vio
              [(pt[4] + .30, dict(boca=8, c='enojo', luz=1)), (ca - .30, dict(c='alerta', boca=0, cab=(-4, 24, 0), mira=(16, 0), cad=(0, 0, 0), cadg=(4, 0, 0), pec=(0, 0, 0)), 's', .20), (ca + .05, dict(cab=(-4, -24, 0), mira=(-16, 0)), 's', .22), (ca + .40, dict(c='verguenza', comis=(1, 1), cab=(4, 0, 8), mira=(0, 0), mD=al('D', .190, 1.360, .040, (-.4, .8, -.3), (-.4, -.4, 0), 'suave', (1, .1, -.1)), mI=JARRA, luz=0), 's', .24), (ca + .85, dict(cab=(4, 0, 8)))], VUELVE(fin - .10, .32, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)), foq((pt[0] + .05, dict(foquito=lugar('Cabeza', (.02, 1.36, -.13), (0, 0, 0)), fopar=.2, alea=.2), 's', .22), (ca, dict(foquito=lugar('Cabeza', (.02, 1.36, -.13), (0, 0, 0)))), (ca + .5, dict(foquito=FOQ_LADO, fopar=0, alea=1), 's', .4)))
    def fx(t, C):
        o = une(*[une(onda('danio', t, q, 0, 0, 1.0 + .15*i, .30) if q <= t < q + .3 else {}) for i, q in enumerate(pt)], palabra_('FxPaf', t, pt[0], (.5, 1.0, .5), .9, .35, gy=0))
        for s_, sg in enumerate((1, -1)):
            p = C[0].espacio('Cabeza')[1]((sg*.20, 1.27, -.09))
            for i in range(2):
                v = ((t - e)*2.0 + i/2) % 1.0
                if e < t < ca - .4 and t - v/2.0 > e - .05: o[f'FxHumo{6 + s_*2 + i}'] = dict(p=p + V(sg*.36*v, .10 + .18*v, 0), g=(60*v, 40*i, 0), s=(.35 + .9*v)*(1 - v**3))
        return o
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.40, fin)]), fx=fx)

@clip('Duerme_loop', 24)
def _(M):          # abrazada a la pelota, con la mejilla encima; el semáforo en amarillo intermitente y Foquito haciendo de velador
    T = 24*C8; ZB = .27
    PIE = lambda g, x: pata((g*x, .078, .40), (g*.45, .9, .42), (0, -.42, .9), 'piso', rod=(g*.9, .8, .25)); MA = lambda g, x, y, z: mano((g*x, y, z), 'piso', (-g*.75, .10, .65), (-g*.55, 0, -.85), 'suave', codo=(g, -.5, -.1))
    def ex(t, q):
        a = TAU*t/T; r = math.sin(2*a); u = max(0.0, r); mu = pulso(t, 3.30, 3.42, 3.62, 3.80)
        return {'+aire': 1.2*r, '+pec': (-2.0*r, 0, 0), '+cab': (1.0*r, 0, 1.6*r + 4*mu), 'bote': .955 - .012*r, 'foluz': .45 + .40*(.5 + .5*math.sin(2*a)), 'fo': (0, 0, 0, 3*r), 'luz': 1.0 if (t/C8) % 4 < 2 else 3.0, 'cola': (-.72 + .05*math.sin(a), 2.7 + .25*math.sin(a) + 1.2*mu), 'boca': 3 + 9*u, 'cach': (1 + .12*u,)*2, 'comis': (.7 + .5*mu,)*2, 'lengua': .35*u}
    BASE_ = dict(raiz=(0, -.430, -.10), eje=(0, .42, 0), gir=(0, 0, 0), cad=(0, 0, 0), cadg=(10, 0, 0), cin=(12, 0, 0), pec=(18, 0, 0), tw=0, cab=(14, 20, 32), pD=PIE(1, .300), pI=PIE(-1, .300), mD=MA(1, .185, .330, .46), mI=MA(-1, .190, .200, .47))
    return dict(K=[(0, dict(BASE_, c='sereno', comis=(.7, .7), pelota=pelota(0, ZB, (0, 24, 0)), semaforo=lugar('piso', (-.80, 0, -.16), (0, 12, 0)), onda=.15, enc=(0, 0, 0), aro0=lugar('piso', (.72, .018, .52), (0, 20, 0)), aro1=lugar('piso', (-.60, .018, .62), (0, 50, 0)), lla=.35, fue=.45, mecha=.25, **{f'bola{i}': lugar('piso', (x, RB, z)) for i, (x, z) in enumerate(((.66, .52), (.80, .46), (.72, .66), (-.46, .84), (.46, .92)))}, foquito=lambda c: (c.espacio('Cabeza')[1]((.10, 1.30, -.02)) + V(.03, .085, 0), giro(12, 26, 0), 1.05), alea=0, fofel=0, fopar=1.0, fobra=0))], extra=ex, vive=0, fx=lambda t, C: zzz(t, T/2, (.24, .98, .30), 0))

# ============================================================================== recibe
@clip('Golpe', 6, (.15,))
def _(M):
    h = M[0]
    def ex(t, q):
        o = malabares(t, q); k = math.exp(-5*max(0, t - h))*lim((t - h)/.06) if t > h else 0.0
        for j in range(5):
            w, l = o[f'bola{j}'][0]; o[f'bola{j}'] = [(1.0, dict(l, p=tuple(V(*l['p']) + V(.16*math.sin(j*2.1), .16 + .10*math.sin(j*3.7), .14*math.cos(j*1.7))*k)))]          # las bolas se desordenan, pero no se cae ninguna
        return o
    return dict(K=[(0, dict(c='normal')), (h + .05, dict(c='dolor', cab=(-20, 16, 0), pec=(-10, 0, 0), cin=(-6, 0, 0), cad=(0, -.03, -.06), tw=18, boca=16, comis=(-.6, -.6), cola=(1.2, .4), luz=1), 'd', .05), (h + .32, dict(c='enojo', boca=4, cad=(.03, -.03, -.02), cadg=(4, 0, -6)), 's', .2), (h + .55, dict(cad=(-.02, -.02, 0), cadg=(6, 0, 4)), 's', .2), (h + 1.0, dict(c='normal', cab=(-8, 0, 0), pec=(-2, 0, 0), cin=(3, 0, 0), cad=(0, -.010, -.010), cadg=(6, 0, 0), tw=-6, boca=9, comis=(.8, .8), cola=(.55, -1), luz=0), 's', .36)], extra=ex, fx=lambda t, C: golpe(1, t, h, (-.10, 1.62, .40), 1.0, gy=0))

@clip('Golpe_fuerte', 30, (.15, 3, 6, 7, 8, 9, 10, 12, 22))
def _(M):          # la bajan de la pelota, queda sentada, y las cinco bolas le caen de a una en el sombrero. La sexta es Foquito
    h, pi, *b = M; to = b[:5]; foqt, sb = b[5], b[6]; fin = 6.36; ZS = -.62; SE = dict(raiz=(0, -.430, ZS), gir=(0, 0, 0), eje=(0, .42, 0), cad=(0, 0, 0), cadg=(-6, 0, 0), cin=(8, 0, 0), pec=(10, 0, 0), tw=0, pD=pata((.200, .078, ZS + .46), (.25, .9, .42), (0, -.42, .9), 'piso', rod=(.3, 1, .3)), pI=pata((-.200, .078, ZS + .46), (-.25, .9, .42), (0, -.42, .9), 'piso', rod=(-.3, 1, .3)))
    RU = Rueda([(0, (0, 0)), (h, (0, 0)), (h + .8, (.92, .12), 'd'), (sb - .7, (.92, .12)), (sb - .05, (0, 0), 's'), (9, (0, 0))]); CA = lambda k: lugar('Cabeza', tuple(BOM + V(0, .125, 0)), (0, 0, 0))
    K = une_k([(0, dict(c='normal', pelota=RU))], [(h + .06, dict(c='dolor', cab=(-30, 0, 0), pec=(-16, 0, 0), cin=(-10, 0, 0), boca=30, comis=(-.8, -.8), mD=al('D', .420, 1.260, .160, (.5, .8, .4), (0, 0, 1), 'abierta'), mI=al('I', .420, 1.200, .160, (.5, .8, .4), (0, 0, 1), 'abierta'), luz=2), 'd', .06), (h + .28, dict(raiz=(0, TR + .20, -.26), gir=(-16, 0, 0), **RECOGE), 'd', .20), (pi, dict(SE), 'a', pi - h - .28), (pi + .05, dict(cad=(0, -.05, 0), cab=(12, 0, 0), c='equis', boca=6, mD=al('D', .330, .440, .120, (.5, -.4, .7), (0, -1, 0), 'plana', (1, .1, -.4)), mI=al('I', .330, .440, .120, (.5, -.4, .7), (0, -1, 0), 'plana', (1, .1, -.4)), cola=(.2, 1.2)), 'a', .08), (pi + .22, dict(cad=(0, 0, 0), cab=(-4, 0, 0)), 's', .16), (pi + .46, dict(c='alerta', boca=2, cab=(-20, 0, 0), mira=(0, 18)), 's', .16)],
              *[[(q - .36, {f'bola{k}': CIELO(k)}, 'p', .004), (q, {f'bola{k}': CA(k)}, 'a', .32), (q + .30, {f'bola{k}': lugar('piso', ((.46, -.50, .60, -.62, .16)[k], RB, ZS + (.46, .34, .12, .66, .92)[k]))}, 'l', .30, ), (sb - .30 + .05*k, {f'bola{k}': lugar('piso', ((.46, -.50, .60, -.62, .16)[k], RB, ZS + (.46, .34, .12, .66, .92)[k]))}), (sb + .15 + .05*k, {f'bola{k}': CIELO(k)}, 'd', .45), (sb + .17 + .05*k, {f'bola{k}': NADA}, 'p', .004), (q + .03, dict(cab=(10, 0, 5*(-1)**k), c='dolor', cad=(0, -.02, 0)), 'l', .03), (q + .14, dict(cab=(-4 - 8*(k < 4), 0, 0), c='enojo' if k > 1 else 'sorpresa', cad=(0, 0, 0)), 's', .10)] for k, q in enumerate(to)],
              [(foqt - .24, dict(c='enojo', cab=(-14, 0, 0), mira=(0, 16))), (foqt, dict(foquito=lugar('Cabeza', tuple(BOM + V(0, .150, 0)), (0, 0, 0)), alea=0, fobra=1, fofel=1), 'a', .40), (foqt + .10, dict(c='aburrido', mira=(0, 10), cab=(0, 0, 0), comis=(-.4, -.4))), (foqt + .70, dict(c='tierno', comis=(.8, .8), cab=(-2, 0, 8))), (foqt + .95, dict(foquito=lugar('Cabeza', tuple(BOM + V(0, .150, 0)), (0, 0, 0)))), (foqt + 1.4, dict(foquito=FOQ_LADO, alea=1, fobra=0), 's', .4)],
              [(sb - .62, dict(cadg=(20, 0, 0), pec=(18, 0, 0), c='esfuerzo', mD=al('D', .300, .560, .260, (.2, -.8, .6), (0, -.4, -1), 'plana', (1, .1, -.4)), mI=al('I', .300, .560, .260, (.2, -.8, .6), (0, -.4, -1), 'plana', (1, .1, -.4))), 's', .3), (sb - .40, dict(ab(0, ZS + .22, 0), eje=(0, 0, 0), cad=(0, -.16, .04), cadg=(26, 0, 0), pec=(10, 0, 0)), 's', .26)], salta(sb, so(), de=(0, 0, ZS + .22), d=.36, alto=.26), [(sb + .1, dict(luz=0, c='enojo'))], VUELVE(fin - .04, .34, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)))
    ex = lambda t, q: malabares(t, q, [(h - .02, fin)], propias={k: (q_ - .36, sb + .17 + .05*k) for k, q_ in enumerate(to)}, mano_libre=.06)
    return dict(K=K, extra=ex, fx=lambda t, C: une(golpe(1, t, h, (0, 1.60, .42), 1.3, gy=0), estalla(0, t, pi, (0, .12, ZS), 1.0, 'derribado', gy=0, picado=6), humo(t, pi, (0, .06, ZS), 1.2, 6, 0, .8, .2, .5), *[palabra_(f'FxTic{k % 2}', t, q, (.34*(-1)**k, 1.25 + .06*k, ZS + .3), 1.1, .20, gy=0) for k, q in enumerate(to)], palabra_('FxTic2', t, foqt, (.30, 1.45, ZS + .3), 1.0, .4, gy=0), aturdido(t, pi + .05, to[0] - .1, 'Cabeza', (0, 1.52, 0), .20)))

@clip('Aturdido_loop', 12)
def _(M):          # las bolas le dan vueltas a la cabeza como estrellitas
    T = 12*C8
    def ex(t, q):
        a = TAU*t/T; o = {}; ro = .07*math.sin(a); c = (ro, .03*math.cos(a)); R = giro(0, 0, 0)
        for i in range(5): f = TAU*i/5 + 2*a; o[f'bola{i}'] = [(1.0, (lambda c_, f=f: (c_.espacio('Cabeza')[1]((.34*math.cos(f), 1.52 + .035*math.sin(2*f), .34*math.sin(f))), lleva(Y, uni(V(math.sin(f), .8, -math.cos(f)))), .90)))]
        f = -3*a; o['foquito'] = [(1.0, lugar('Cabeza', (.24*math.cos(f), 1.72, .24*math.sin(f)), (0, -math.degrees(f), 20)))]
        o.update({'pelota': [(1.0, pelota(c[0], c[1], (math.degrees(c[1]/RP), 0, -math.degrees(c[0]/RP))))], '+raiz': (c[0], 0, c[1]), 'pD': [(1.0, en_pelota(.090, .03 - .03*math.cos(a), 18, c))], 'pI': [(1.0, en_pelota(-.090, .03 + .03*math.cos(a), -18, c))], '+cadg': (5*math.cos(a), 0, -9*math.sin(a)), '+pec': (6*math.cos(a), 0, 8*math.sin(a)), '+cab': (9*math.cos(a + .6), 0, 11*math.sin(a + .6)), 'mareo': 1.0, 'cola': (-.4 + .2*math.sin(a), .8*math.cos(a)), 'luz': float(int(t/C8) % 4)}); return o
    return dict(K=[(0, dict(c='mareo', boca=16, lengua=.8, comis=(-.4, -.4), mD=al('D', .310, .740, .160, (.2, -.8, .4), (-.7, 0, 0), 'floja'), mI=al('I', .310, .700, .160, (.2, -.8, .4), (-.7, 0, 0), 'floja'), cad=(0, -.04, 0), cab=(4, 0, 0), alea=1.2, fopar=.3))], extra=ex, vive=0)

@clip('Bloqueo', 12, (2, 5))
def _(M):          # se baja, levanta la pelota con las dos manos y se esconde atrás: el golpe rebota
    ar, go = M; fin = 2.46; PF = lugar('raiz', (0, .660, .470), (0, 0, 0)); AG = dict(mD=al('D', .235, .700, .400, (.1, .3, 1), (-1, 0, .3), 'abierta', (1, -.2, -.3)), mI=al('I', .235, .700, .400, (.1, .3, 1), (-1, 0, .3), 'abierta', (1, -.2, -.3))); FR = ab(0, -.10, 0, 0, 1.2)
    K = une_k([(0, dict(c='alerta'))], [(.10, dict(cad=(0, -.05, 0)), 's', .1), (.26, dict(raiz=(0, TR + .06, -.10), **RECOGE), 'd', .16), (ar - .04, dict(FR, cad=(0, -.14, 0), cadg=(20, 0, 0)), 'a', .16), (ar - .04, dict(AG), 's', .18), (.24, dict(pelota=pelota(0, 0, (0, 0, 0)))), (ar + .02, dict(pelota=PF), 's', .20), (ar + .10, dict(cad=(0, -.17, -.02), cadg=(18, 0, 0), pec=(16, 0, 0), cab=(-2, 0, 0), c='miedo', boca=2, mira=(0, 6), cola=(.2, .8), luz=1), 's', .14), (go - .02, dict(c='esfuerzo')), (go + .05, dict(pelota=lugar('raiz', (0, .640, .400), (0, 0, 0)), bote=.80, cad=(0, -.17, -.09)), 'd', .05), (go + .20, dict(pelota=lugar('raiz', (0, .665, .500), (0, 0, 0)), bote=1.08, cad=(0, -.15, 0)), 's', .12), (go + .32, dict(pelota=PF, bote=1.0), 's', .12), (go + .50, dict(c='astuto', comis=(1, .5), cab=(-10, 10, 0), cad=(0, -.06, 0), luz=0), 's', .2), (go + .62, dict(pelota=PF)), (go + .86, dict(pelota=pelota(0, 0, (0, 0, 0))), 'a', .22), (go + .66, dict(mD=al('D', .330, .860, .320, (0, .2, 1), (-.4, .9, 0), 'abierta', (.8, -.7, -.3)), mI=al('I', .330, .860, .320, (0, .2, 1), (-.4, .9, 0), 'abierta', (.8, -.7, -.3))), 's', .2)], [(go + .70, dict(RECOGE, raiz=(0, .46, -.04)), 'd', .2), (go + .82, dict(raiz=(0, TR + .10, 0)), 'd', .12), (go + 1.0, dict(so(), cad=(0, -.08, 0), cadg=(12, 0, 0)), 'a', .14)], VUELVE(fin - .06, .28, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)), foq((ar + .1, dict(foquito=lugar('raiz', (.10, 1.00, -.22), (0, 0, 0)), fopar=.4), 's', .2), (go + .4, dict(foquito=lugar('raiz', (.10, 1.00, -.22), (0, 0, 0)), fopar=0)), (go + .9, dict(foquito=FOQ_LADO), 's', .3)))
    return dict(K=K, extra=lambda t, q: malabares(t, q, [(.0, fin)], mano_libre=.12), fx=lambda t, C: une(palabra_('FxBoing1', t, go, (.02, 1.75, .6), 1.1, .5, gy=0), golpe(3, t, go, (0, .80, .72), 1.1, gy=0), onda('frenado', t, go, 0, .2, 1.1, .35)))

@clip('Victoria', 36, (4, 5, 6, 7, 8, 12, 24))
def _(M):          # caza las cinco bolas con el sombrero, se lo pone encendido, y sale el fuego por arriba
    *cz, po, ve = M; fin = 7.64; GO = lambda x, y, z: lugar('raiz', (x, y, z), (188, 0, 0)); XS = (.02, .30, -.22, .26, -.14)
    HAT = lambda x, y=1.05: dict(bombin=GO(x, y, .40), mD=al('D', .150 + x, y - .045, .400, (-.5, -.1, .8), (-.6, .8, 0), 'agarra', (1, -.5, -.3)), mI=ref('I', mano((.150 - x, y - .045, .400), 'raiz', (-.5, -.1, .8), (-.6, .8, 0), 'agarra', codo=(1, -.5, -.3))))
    BR = dict(mD=al('D', .440, 1.300, .080, (.7, .8, .1), (0, .3, 1), 'abierta', (.9, -.1, -.3)), mI=al('I', .440, 1.300, .080, (.7, .8, .1), (0, .3, 1), 'abierta', (.9, -.1, -.3)))
    K = une_k([(0, dict(c='concentra'))], [(.40, dict(mD=al('D', .150, 1.330, .150, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0)), mI=al('I', .150, 1.330, .150, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0))), 's', .2), (.42, dict(bombin=None)), (cz[0] - .10, dict(HAT(XS[0]), c='ilusion', cab=(-24, 0, 0), mira=(0, 18)), 's', .3)],
              *[[(q - .02, dict(HAT(XS[k]), cadg=(4, 0, -14*XS[k]), cad=(XS[k]*.22, -.02, 0)), 's', .17), (q + .05, dict(cad=(XS[k]*.22, -.07, 0)), 'd', .05), (q - .40, {f'bola{k}': CIELO(k)}, 'p', .004), (q, {f'bola{k}': lugar('raiz', (XS[k], 1.06, .40))}, 'a', .36), (q + .02, {f'bola{k}': NADA}, 'p', .004)] for k, q in enumerate(cz)],
              # se lo pone
              [(cz[4] + .30, dict(HAT(0, 1.02), cad=(0, -.03, 0), cadg=(6, 0, 0), cab=(4, 0, 0), c='astuto', mira=(0, -8), boca=2), 's', .22), (po - .06, dict(bombin=lugar('Cabeza', tuple(BOM), (180, 0, 0))), 's', .26), (po - .04, dict(mD=al('D', .170, 1.350, .110, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0)), mI=al('I', .170, 1.350, .110, (-.6, .4, .3), (-.2, -.9, 0), 'agarra', (1, .1, 0))), 's', .26), (po, dict(bombin=None), 'p', .02), (po + .04, dict(cad=(0, -.09, 0), c='esfuerzo'), 'a', .08), (po + .34, dict(BR, cad=(0, .04, 0), cadg=(-6, 0, 0), pec=(-14, 0, 0), cab=(-14, 0, 0), c='emocion', boca=30, comis=(1, 1), bombin=lambda c: (c.espacio('Cabeza')[1](BOM) + Y*(.16 + .05*math.sin(c.q_t*15)), c.espacio('Cabeza')[0] @ ry(c.q_t*9), 1.0)), 'r', .26)], *[[(po + .60 + .22*i, dict(cad=(.03*(-1)**i, (-.05, .03)[i % 2], 0), cadg=(-2, 0, 6*(-1)**(i//2)), cab=(-10, 0, 8*(-1)**(i//2))), 's', .20)] for i in range(9)],
              [(ve - .30, dict(bombin=lambda c: (c.espacio('Cabeza')[1](BOM) + Y*(.16 + .05*math.sin(c.q_t*15)), c.espacio('Cabeza')[0] @ ry(c.q_t*9), 1.0))), (ve - .12, dict(bombin=None), 'a', .16), (ve, dict(mD=al('D', .060, .850, .300, (-.8, .1, .2), (0, 0, -1), 'plana', (1, -.3, -.2)), mI=al('I', .430, .880, -.060, (.8, .1, -.4), (0, .4, 1), 'abierta', (.8, -.1, -.5)), cadg=(30, 0, 0), pec=(26, 0, 0), cin=(8, 0, 0), cab=(12, 0, 0), cad=(0, -.05, -.05), c='sereno', boca=0), 's', .32), (ve + .55, dict(cadg=(30, 0, 0))), (ve + .90, dict(cadg=(3, 0, 0), pec=(-6, 0, 0), cin=(2, 0, 0), cab=(-6, 0, 0), cad=(0, 0, 0), c='orgullo', comis=(1, 1)), 's', .3)], VUELVE(fin - .10, .36, c='normal', comis=(.8, .8), mira=(0, 6), cin=(3, 0, 0)), foq((cz[0], dict(foquito=lugar('raiz', (.52, 1.56, .10), (0, -10, 0)))), (po + .4, dict(fobra=1, fofel=1)), (ve - .2, dict(fobra=1)), (ve + .1, dict(fo=(0, 26, 0, 0), fobra=0), 's', .3), (ve + .8, dict(fo=(0, 0, 0, 0)), 's', .3)), [(po + .10 + .22*i, dict(luz=i % 3), 'p', .004) for i in range(12)], [(ve, dict(luz=0), 'p', .004)])
    ex = lambda t, q: malabares(t, q, [(.14, fin)], propias={k: (q_ - .40, fin - .60) for k, q_ in enumerate(cz)}) if t < cz[4] + .1 else malabares(t, q, [(.14, fin)])
    def fx(t, C):
        o = une(*[chispas(t, q, q + .22, (XS[k], 1.62, .40), 4, .7, i0=2*k) if q <= t < q + .22 else {} for k, q in enumerate(cz)], palabra_('FxFin', t, po + .08, (0, 2.95, .1), 1.0, 1.7, gy=0), papel(t, po + .10, (0, 2.4, .1), 1.7, 24, 0, 2.2, 2.6, 1.3), *[estalla(k % 3, t, po + .25 + .42*k, ((-1)**k*(.75 + .10*k), 2.6 + .15*(k % 2), -.4), 1.25, ('quemado', 'elevado', 'curada', 'aturdido', 'cegado')[k], piso=False, gy=0, an=k % 4, picado=0) if t >= po + .25 + .42*k and t < po + .25 + .42*k + .7 else {} for k in range(4)], corazones_(t, ve + .5, (0, 2.3, .2), 1.4))
        k = pulso(t, po + .04, po + .14, ve - .34, ve - .14)
        if k > .02: b = C[0].espacio('Cabeza')[1](BOM + V(0, .02, 0)); [o.update(llama_(i, t, tuple(b + V(.055*math.cos(i*1.3), 0, .055*math.sin(i*1.3))), k*(1.15 + .25*(i % 2)))) for i in range(5)]
        return o
    return dict(K=K, extra=ex, fx=fx)

@clip('Muerte', 36, (.15, 5, 8, 9.5, 11, 12.5, 14, 17, 25))
def _(M):          # la muerte de una artista: la mano en la frente, tres tambaleos, y un ojo abierto por si en el sombrero cayó una moneda
    h, ca, *bo, fq, ojo = M; T = 36*C8; PISO_B = ((-.34, .56), (.28, .66), (.70, .60), (-.66, .26), (1.42, .34)); X0 = .50
    RU = Rueda([(0, (0, 0)), (ca - .34, (0, 0)), (ca + .9, (-.36, -.62), 'd'), (9, (-.40, -.66), 'd')]); FREN = al('D', .090, 1.330, .180, (-.8, .5, 0), (0, .3, 1), 'suave', (1, .2, 0)); HAT0 = lugar('piso', (1.04, .118, .56), (180, 20, 0), 1.0)
    def bola(k):
        x, z = PISO_B[k]; t1 = bo[k]
        def f(c):
            t = c.q_t
            if t < t1: u = lim((t - t1 + .62)/.62); return V(x*.8, 4.2 + (RB - 4.2)*u*u, z*.8), I3, 1.0
            u = t - t1; y = 0.0
            for a_, b_, H in ((0, .42, .30), (.42, .68, .10), (.68, .82, .03)):
                if a_ <= u < b_: v = (u - a_)/(b_ - a_); y = 4*H*v*(1 - v)
            w = suave(lim(u/1.1)); return V(x*(.8 + .2*w), RB + y, z*(.8 + .2*w)), I3, 1.0
        return f
    ACOST = dict(raiz=(X0, -.40, .02), gir=(0, 8, -90), flojo=1, mD=mano((.205, 1.350, .150), 'raiz', (.05, 1, .15), (-.6, 0, 1), 'floja', codo=(.8, .2, .5)), mI=mano((-.075, 1.325, .195), 'raiz', (.7, .6, 0), (0, .2, 1), 'suave', codo=(-1, .1, .1)), pD=pata((.120, .070, .040), (.15, -.7, 1), (0, -1, -.6), 'raiz', rod=(.2, .2, 1)), pI=pata((-.050, .235, .230), (-.05, -.8, .8), (0, -.8, -.8), 'raiz', rod=(-.1, .3, 1)))
    K = une_k([(0, dict(c='normal', pelota=RU))], [(h + .06, dict(c='susto', cab=(-26, 0, 0), pec=(-12, 0, 0), cin=(-6, 0, 0), boca=24, cad=(0, -.02, -.05), luz=1), 'd', .06), (h + .34, dict(c='sorpresa', mI=al('I', .060, .840, .300, (-.6, .4, 0), (0, 0, -1), 'plana', (1, -.5, -.1)), mD=FREN, cab=(-20, 16, 10), pec=(-8, 0, 0)), 's', .22), (h + .55, dict(c='dolor', boca=14, comis=(-1, -1)))], *[[(h + .62 + .20*i, dict(cad=(.05*(-1)**i, -.03, -.02*i), cadg=(-2 - 2*i, 0, -8*(-1)**i), cab=(-18, 16*(-1)**i, 12*(-1)**i)), 's', .18)] for i in range(3)],
              # se cae de lado, tiesa, como en las óperas
              [(ca - .34, dict(cadg=(-6, 0, 0), pec=(-10, 0, -6), cab=(-20, 0, -10), c='sereno', boca=20)), (ca - .17, dict(raiz=(.24, TR + .06, 0), gir=(0, 4, -40), pD=pata((.12, .14, .10), (.2, -.3, 1), (0, -1, -.1), 'raiz'), pI=pata((-.12, .20, .10), (-.2, -.3, 1), (0, -1, -.1), 'raiz')), 'l', .17), (ca - .02, dict(cae=0), 'l'), (ca, dict(ACOST, cadg=(0, 0, 0), cin=(0, 0, 0), pec=(0, 0, 0), cad=(0, 0, 0)), 'a', .17), (ca + .01, dict(cae=1, bota=0), 'l', .03), (ca + .14, dict(bota=.12), 'd', .12), (ca + .28, dict(bota=0), 'a', .14), (ca + .10, dict(c='equis', boca=24, lengua=1, comis=(-.6, -.6), cab=(4, 0, 14), luz=2)), (ca + .5, dict(cab=(6, 0, -6), pec=(4, 0, 0), boca=10, cola=(-.3, .6)))],
              # el sombrero salta, rueda y queda boca arriba, como cuando lo pasa
              [(ca, dict(bombin=None)), (ca + .26, dict(bombin=lugar('piso', (1.20, .62, .40), (90, 20, 40))), 'd', .24), (ca + .52, dict(bombin=lugar('piso', (1.08, .14, .54), (170, 20, 14))), 'a', .24), (ca + .68, dict(bombin=lugar('piso', (1.05, .125, .56), (180, 20, -9))), 's', .14), (ca + .84, dict(bombin=HAT0), 's', .14)],
              *[[(bo[k] - .62, {f'bola{k}': bola(k)}, 'p', .004), (bo[k] + .04, dict(cab=(4, 0, -2 - 5*(-1)**k)), 'd', .04), (bo[k] + .2, dict(cab=(6, 0, -6)), 's', .14)] for k in range(5)], [(bo[k] + .60, dict(fue=1 - .19*(k + 1))) for k in range(5)],
              # Foquito llega, se saca la corona y baja la cabeza
              foq((ca + .2, dict(foquito=lugar('mundo', (.10, 1.95, .20), (0, 30, 0)), fofel=0)), (fq, dict(foquito=lugar('mundo', (.88, .53, .16), (0, 50, 0), 1.15), alea=.6, fopar=.35, focab=(24, 0, 0)), 's', .9), (fq + .30, dict(gorro=.002, alea=0), 's', .2)), [(fq + .30 + .3*i, dict(luz=(1, 3)[i % 2]), 'p', .004) for i in range(6)],
              # ¿y? ... ni una moneda
              [(ojo - .30, dict(c='equis', equis=1)), (ojo - .04, dict(equis=0, up=(-12, 42), lo=(14, 42), pup=(.8, .8), mira=(0, 4), lengua=.6), 's', .10), (ojo + .55, dict(mira=(0, 4))), (ojo + .72, dict(mira=(4, -16), cab=(16, 0, -6)), 's', .16), (ojo + 1.25, dict(mira=(4, -16), cab=(16, 0, -6))), (ojo + 1.45, dict(up=(-12, -12), lo=(14, 14), boca=8, lengua=.9), 's', .10), (ojo + 1.50, dict(equis=1, cab=(2, 0, -10)), 's', .20), (ojo + .55, dict(mecha=.0, lla=.25, fue=.03)), (T - .2, dict(foluz=.55))])
    ex = lambda t, q: malabares(t, q, [(h - .02, 99)], propias={k: (q_ - .62, 99) for k, q_ in enumerate(bo)}, mano_libre=.06)
    return dict(K=K, extra=ex, fx=lambda t, C: une(golpe(1, t, h, (0, 1.62, .40), 1.3, gy=0), estalla(0, t, ca, (.70, .12, .10), 1.3, 'derribado', gy=0, picado=8), humo(t, ca, (.65, .06, .10), 1.5, 6, 0, .9, .2, .8), *[palabra_(f'FxTic{k % 2}', t, q, (PISO_B[k][0]*.8, .42, PISO_B[k][1]*.8 + .1), 1.0, .24, gy=0) for k, q in enumerate(bo)], lagrimas_fo(t, fq + .5, T, C)))
def lagrimas_fo(t, t0, t1, C):
    o = {}
    if t0 < t < t1 - .05:
        for i in range(2): v = ((t - t0)*1.1 + i*.5) % 1.0; o[f'FxGota{i}'] = dict(p=C[0].espacio('Foquito')[1]((.62 + .030*(1 if i else -1), 1.865 - .16*v, .262)), s=.75*(1 - v**4))
    return o
