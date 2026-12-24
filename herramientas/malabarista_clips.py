"""Clips de la Salamandra Malabarista: esperas, paseos y emociones. Los ataques van aparte.

Quién es: la reina del semáforo. Donde planta sus faroles empieza la función, y la hace completa aunque el público sea una piedra. Jura que nunca se le
ha caído una bola (se le caen cuando nadie mira) y guarda como un tesoro la única moneda que le dieron, en la cinta del bombín.
Foquito, la luciérnaga que se cree fuego, se mete entre las bolas para que también la lancen.
"""
import math
import numpy as np
from marcial import *
import malabarista_cuerpo as L, malabarista as Ma
from malabarista_cuerpo import malabar, arcoiris, empuna, PARADA, vuela, en_pelota, pelota, NADA, NADAP, CARCAJ, SEMAFORO, RP, RB, ALTO_P

CLIPS, MARCAS = {}, {}; B = 2/9          # una corchea: un lanzamiento
def clip(nombre, T, marcas=(), base=None):
    """T y marcas en pulsos."""
    def dec(f): CLIPS[nombre] = (round(T*B, 4), f, base); MARCAS[nombre] = tuple(round(q*B, 4) for q in marcas); return f
    return dec
ld = ref

def pone(O, foq):
    """De la lista de cosas en el aire a los lugares de cada objeto: la número «foq» es Foquito, que va con los brazos arriba."""
    q, j = {}, 0
    for i, (p, v, en) in enumerate(O):
        if i == foq: q['foquito'] = [(1.0, lugar('raiz', tuple(p + V(0, .004, 0)), (-14*lim(v[1]/4, -1, 1), 0, -16*lim(v[0]/1.0, -1, 1))))]; q['fobra'] = 1.0 if not en else .2; q['alea'] = .25 if not en else 0.0; q['fofel'] = 1.0 if not en else 0.0; continue
        q[f'bola{j}'] = [(1.0, vuela(p, v))]; j += 1
    return q
PA = B          # el arcoíris: un lanzamiento por corchea, seis cosas en el aire
def arco6(t, foq=2, **k): mD, mI, O = arcoiris(t, 6, PA, **k); return dict(pone(O, foq), mD=[(1.0, mD)], mI=[(1.0, mI)])
def lanza5(t, foq=2, **k):
    """Cinco en cascada: cuatro bolas y Foquito."""
    mD, mI, O = malabar(t, 5, B, **k); return dict(pone(O, foq), mD=[(1.0, mD)], mI=[(1.0, mI)])

@clip('Guardia_loop', 6*PA/B*2)
def _(M):
    T = 12*PA
    def ex(t, q):
        a = TAU*t/T; b = TAU*t/(3*PA); ro = .030*math.sin(a); gi = math.degrees(ro/RP); u = arco6(t); c = (ro, 0)
        u.update({'pelota': [(1.0, pelota(ro, 0, (0, 0, -gi)))], '+raiz': (ro, .010*math.cos(b), 0), 'pD': [(1.0, en_pelota(.082, .018 + .016*math.sin(a), 16, c))], 'pI': [(1.0, en_pelota(-.080, .058 - .016*math.sin(a), -14, c))], '+cadg': (0, 0, -3*math.cos(a)), '+pec': (0, 4*math.sin(b), 2.5*math.cos(a)), '+cab': (2.0*math.cos(b), 6*math.sin(b + .6), 3*math.sin(a)), 'mira': (11*math.sin(b + .6), 9 + 5*math.cos(b)), '+cola': (.12*math.sin(b), .35*math.sin(a)), 'boca': 9 + 3*math.cos(b)}); return u
    return dict(K=[(0, dict(c='normal'))], extra=ex, vive=.6, pest=(1.1,))

# ------------------------------------------------------------------------------ poses para la lámina del diseño
SUELTO = {f'bola{i}': NADA for i in range(5)}
def aro_brazo(l, atras=.105): f, p, t_ = L._mano0(l); g = uni(-t_*.9 + p*.3); return lugar('Mano' + l, tuple(-f*atras + g*(Ma.RAR - .058)), lleva(Y, uni(f + g*.24)))
@clip('Pose_equilibrio_loop', 4, base=PARADA)
def _(M):
    nz = Ma.cara_(0, 9, .004)
    def ex(t, q): return {'semaforo': [(1.0, lambda c: (c.espacio('Cabeza')[1](nz), giro(0, 20, 2.0), 1.0))], 'foquito': [(1.0, lambda c: (c.espacio('Cabeza')[1](nz) + V(.012, 1.795, 0), giro(0, 10, 0), 1.0))]}
    return dict(K=[(0, dict(c='concentra', up=(56, 56), lo=(40, 40), pup=(.66, .66), ceja=((8, -2), (8, -2)), ceno=(0, 0), mira=(0, 20), boca=5, lengua=.75, cab=(-52, 0, 0), pec=(-10, 0, 0), cin=(-4, 0, 0), cad=(-.055, -.015, 0), pD=pata((.215, .330, .190), (.35, -.55, .75), (0, -.80, -.55), 'raiz', rod=(.75, .5, 1)), pI=pie(-.045, .0, -6),
        mD=mano((.560, .980, .050), 'raiz', (1, .35, .10), (0, -.35, 1), 'abierta', codo=(.4, -1, -.2)), mI=mano((-.560, .900, .050), 'raiz', (-1, .10, .10), (0, -.35, 1), 'abierta', codo=(-.4, -1, -.2)), aro0=aro_brazo('D'), aro1=aro_brazo('I'), enc=(0, 0, 1), cola=(.35, 1.0), pelota=pelota(.95, -.55, (20, 0, 30)), fobra=1.0, alea=.2, fofel=1.0))], extra=ex, vive=0)
@clip('Pose_alto_loop', 4)
def _(M): return dict(K=[(0, dict(c='enojo', ceno=(17, 17), up=(36, 36), lo=(34, 34), mira=(0, -4), boca=15, luz=2, cadg=(10, 0, 0), pec=(6, 0, 0), tw=24, cab=(-4, 0, 0), mI=mano((-.215, 1.010, .500), 'raiz', (-.05, 1, .05), (.10, 0, 1), 'abierta', codo=(-.8, -.9, -.2)), mD=mano((.420, 1.120, -.130), 'raiz', (-.10, .30, 1), (-1, .1, .1), 'agarra', codo=(1, -.2, -.5)), clava0=empuna('D'), mecha=1.0, foquito=lugar('raiz', (.300, 1.560, .080), (0, -10, 8)), fobra=1.0, cola=(.9, -1.1), semaforo=lugar('piso', (-.62, 0, -.30), (0, 10, 0))))], vive=0)
@clip('Pose_gorra_loop', 4, base=PARADA)
def _(M): return dict(K=[(0, dict(c='ilusion', mira=(0, 6), boca=11, comis=(1, 1), cab=(6, 0, 9), pec=(12, 0, 0), cin=(6, 0, 0), cadg=(8, 0, 0), mD=mano((.165, .800, .400), 'raiz', (-.75, -.10, .65), (-.45, 1, -.1), 'suave', codo=(1, -.5, -.3)), mI=mano((-.165, .800, .400), 'raiz', (.75, -.10, .65), (.45, 1, -.1), 'suave', codo=(-1, -.5, -.3)), bombin=lugar('raiz', (0, .915, .455), giro(196, 0, 0)), foquito=lugar('raiz', (.0, .935, .450), (4, 0, 0)), alea=0.0, fofel=1.0, fobra=.75, cola=(.5, -1.0), enc=(0, 1, 0), pelota=pelota(-.62, -.42, (0, 0, 24)), semaforo=lugar('piso', (-.98, 0, -.05), (0, 16, 0))))], vive=0)
@clip('Pose_se_cayo_loop', 4, base=PARADA)
def _(M): return dict(K=[(0, dict(c='verguenza', up=(46, 46), lo=(48, 48), mira=(27, 14), boca=4, comis=(-.5, -.5), lengua=0, cab=(-6, 26, -8), pec=(-4, 0, 0), tw=-10, mD=mano((.075, .640, -.190), 'raiz', (-1, -.25, 0), (0, .1, -1), 'suave', codo=(1, -.2, -.6)), mI=mano((-.075, .610, -.215), 'raiz', (1, -.25, 0), (0, .1, -1), 'suave', codo=(-1, -.2, -.6)), bola0=lugar('piso', (-.330, RB, .360), (0, 0, 0)), foquito=lugar('piso', (-.520, .330, .300), (0, 42, 0)), fobra=0.0, alea=.7, fofel=0.0, focab=(26, 0, 0), cola=(.35, -.7), enc=(1, 0, 0), luz=1, pelota=pelota(.72, -.40, (0, 0, -30)), semaforo=lugar('piso', (-.86, 0, -.35), (0, 16, 0))))], vive=0)

def recluta():
    """El rival de práctica viene a ver la función: trae la entrada pegada en el pecho (fila 1) y un cucurucho de cabritas en la espalda."""
    import recluta as Q; from prismas import rgb, mz; m = Q.construir(); H = rgb('#ffd45a'); m.en('Torax'); T_ = m._tris(['Torax']); p, n = m.pegar(['Torax'], [V(-.085, .90, .6)], [V(0, 0, -1)], 1.0)[0]; E = Ma.placa_(p + n*.004, n); ca, sa = math.cos(-.16), math.sin(-.16); e = lambda x, y, h: E(x*ca - y*sa, x*sa + y*ca, h)
    m.loft([np.array([e(x*.052*k, y*.032*k, h) for x, y in ((-1, -1), (-.3, -.92), (.4, -1), (1, -.95), (.97, .2), (1, 1), (.2, .94), (-1, 1))]) for h, k in ((-.004, 1), (.004, 1), (.0055, .95))], H, 'Tela', (False, True), jit=.04); Ma.escribe(m, lambda x, y: e(x, .011 + y, .0068), 'FILA', .018, .0125, .0175, .0022, Ma.R2, 'Tela'); Ma.escribe(m, lambda x, y: e(x, -.013 + y, .0068), 'I', .018, .012, .0175, .0026, Ma.R2, 'Tela'); m.ancho_max = 1.55; return Q.montar(m)
def clips(solo=None):
    out = []
    for n, (T, f, base) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); out.append(Clip(n, T, actuar(L, d['K'], d.get('extra'), d.get('fx'), base_=d.get('base', base), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0), golpes=d.get('golpes', ()))))
    return out
def todos(solo=None): import malabarista_vida, malabarista_ataques as A; return clips(solo) + A.clips(solo)
def animar(m, solo=None): mr = recluta(); hornear(m, mr, todos(solo), procesos=2); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from malabarista_ataques import IMP; import malabarista_ataques2, malabarista_vida; return dict(MARCAS, **IMP)
