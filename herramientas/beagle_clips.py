"""Cómo se mueve el Beagle rastreador, él y ella. Un perro de caza de verdad: la nariz manda y el cuerpo la sigue; la cola arriba, como una bandera. El arma nunca le estorba.

    import beagle_clips as K; K.animar(m, G, escala)          G: beagle_vivo

El esqueleto está en beagle_huesos.py; los tiros y las quince habilidades, en beagle_pelea.py; las emociones y las gracias, en beagle_gestos.py. Las ayudas de las manos y del horneado son
las del Esfinge (esfinge_clips.py), pero lo que lleva no es un bastón: `ar` la toma como arma de fuego, y `baston` (la de los otros) se traduce a eso, con el cañón para donde iba el bastón.
Cada clip sale de un reposo y vuelve a uno: 'I' = Idle, 'G' = Guardia, 'L' = Libre, 'K' = Guardia sin arma; con las dos pistolas, 'i' = Idle_p y 'g' = Guardia_p.
Los nombres y los segundos son los de los gatos.
"""
import math, random
import numpy as np
import beagle_huesos as AH
from beagle_huesos import *
import esfinge_clips as C
from esfinge_clips import el, KB, ELLA, E_, SUELTA_D, SUELTA, TA, mm, pie, mano
C.esqueleto, C.inercia, C.PROPIO = AH.esqueleto, AH.inercia, AH.PROPIO
CARA = dict(pupila=1.0, cejaD=.12, cejaI=.12, cenoD=-4, cenoI=-4, sonrie=(.55, .55), parpadoD=.04, parpadoI=.04)
BASE = dict(C.BASE, **{k: v for k, v in AH.PROPIO.items() if k not in C.BASE}); BASE.update(CARA, cadera=el((-.020, -.028, 0), (.034, -.028, 0)), giro=el((-1, 5, 1.8), (-1, -5, -3.0)), torso=el((-2, 2, -3.0), (-3, -2, 4.4)), cabeza=el((-2, 0, 1.4), (-2, 0, -2.4)), cola=(14, 0, 0))
_con, mas, claves = posturas(BASE, AH.AT, arco=('manoD', 'manoI'))

# ------------------------------------------------------------------------------ el arma en las manos
X2 = .40                                                                                                                # dónde la toma la izquierda: por debajo de la madera del cañón
def _izq(Q, f, a, x2, polo2): d = uni(a*.75 + cruz(f, a)*.55); e = E_['e']; RD = M_(f, cruz(d, f)); return mano(Q + f*x2 - a*.030 - RD @ e.ma['D']['M'].T @ e.agarre['D'], f, d, 1.0, 'R', polo2)
def ar(Q, f, a=(0, 1, 0), x2=None, w='R', polo=(.95, -.60, -.45), polo2=(.9, -.8, -.1)):
    """El arma con el puño derecho en Q, apuntando hacia f y con el lomo hacia a. x2: a qué distancia del puño la sostiene la izquierda (None: esa mano queda libre)."""
    e = E_['e']; Q, f = np.array(Q, float), uni(np.array(f, float)); a = np.array(a, float); a = uni(a - f*np.dot(a, f)); RM = M_(a, cruz(f, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q - RM @ e.agarre['I'], a, f, 1.0, w, polo), desliza=0.0, rueda=0.0, dosm=(0, X2, 0, 0, 1))
    if x2 is not None: r['manoD'] = _izq(Q, f, a, x2, polo2); r['dosm'] = (1, x2, 0, 0, 1)
    return r
def iz(Q, f, a=(0, 1, 0), w='R', polo=(1.0, -.5, -.3)):
    """La otra pistola, en la izquierda."""
    f = uni(np.array(f, float)); a = np.array(a, float); return C.puño('D', Q, uni(a - f*np.dot(a, f)), f, w, polo)
def dos(QI, fI, QD, fD, aI=(0, 1, 0), aD=(0, 1, 0), w='R', polo=(.95, -.60, -.45), polo2=(1.0, -.5, -.3)): return dict(ar(QI, fI, aI, w=w, polo=polo), manoD=iz(QD, fD, aD, w, polo2), forma=1.0)
def suelta(x, y, z, f, a=(0, 1, 0), k=1): f = uni(np.array(f, float)); a = np.array(a, float); return (k, x, y, z, *uni(a - f*np.dot(a, f)), *f)          # el arma fuera de la mano: basL
def baston(Q, eje, frente=None, u2=None, ug=0.0, uq=0.0, d=None, d2=None, w='R', polo=(.95, -.60, -.45), polo2=(.9, -.8, -.1)):
    """Lo que en los otros es tomar el bastón, aquí es el arma con el cañón hacia donde iba el cubo y el gatillo hacia afuera."""
    a = uni(np.array(eje, float)); Q1 = np.array(Q, float) + a*(ug - uq); return ar(Q1, a, -C._dedos('I', Q1, a, d), None if u2 is None else X2, w, polo, polo2)
def agarra(p, e, w):
    """La izquierda sigue al arma según dónde quedó la derecha."""
    q, o = p['manoI'], p['manoD']; a, f = uni(q[3:6]), uni(q[6:9]); f = uni(f - a*np.dot(a, f)); RM = M_(a, cruz(f, a)) @ e.ma['I']['M'].T; c = _izq(q[:3] + RM @ e.agarre['I'], f, a, float(p['dosm'][1]), (.9, -.8, -.1))
    R = mezcla_giro(M_(uni(o[3:6]), cruz(uni(o[6:9]), uni(o[3:6]))), M_(c[3:6], cruz(c[6:9], c[3:6])), w); o[:3] = o[:3]*(1 - w) + np.array(c[:3])*w; o[3:6], o[6:9] = R[:, 0], R[:, 2]; o[9] = o[9]*(1 - w) + w; o[10:13] = o[10:13]*(1 - w) + q[10:13]*w
AL_HOMBRO = dict(Q=(-.52*KB, 1.00, .34), f=(-.22, .96, .06), a=(.10, .05, -1))
CINTURA = lambda: C.palma('D', (.300, .965, .215), (-.85, -.30, .25), (-.25, .05, -.95), .35, 'R', polo=(1.0, .1, -.6))          # la de ella, en la cintura
def con(b=None, **k):
    if b is None:
        if 'manoI' not in k and E_.get('e') is not None: k = {**ar(**AL_HOMBRO), **k}
        if ELLA and 'manoD' not in k and E_.get('e') is not None: k['manoD'] = CINTURA()
    return _con(b, **k)
for n_, v_ in dict(BASE=BASE, con=con, mas=mas, claves=claves, baston=baston, agarra=agarra).items(): setattr(C, n_, v_)
from esfinge_clips import *
import esfinge_clips as C
palma, puño = C.palma, C.puño
def olfa(p, t, t0, t1, a=4.0, hz=5.5):
    """Olfatea: la nariz a golpecitos, y la cabeza que la sigue."""
    k = tramo(t, t0, t1, .08, .10); w = max(0, math.sin(TAU*(t - t0)*hz)); mas(p, nariz=-a*k*w, cabeza=(-1.4*k*w, 0, 0), respira=.5*k*w); return k
def boca_de(W, pos, x=None, forma=0):
    """Dónde está la boca del cañón (x: a qué distancia del puño)."""
    e = E_['e']; x = (.93, .52, 1.32)[forma] if x is None else x; return pos['Baston'] + W['Baston'] @ (e.frente*x + e.ma['I']['a']*(.121, .120, .107)[forma])
def boca_iz(W, pos, x=.52): e = E_['e']; q = e.ma['D']; f = uni(q['d'] - q['a']*np.dot(q['d'], q['a'])); return pos['PistolaD'] + W['PistolaD'] @ (f*x + q['a']*.120)
def hacia(W): return W['Baston'] @ E_['e'].frente

# ------------------------------------------------------------------------------ quieto
T_IDLE = 6.0
def p_idle(t):
    """El arma al hombro. Algo huele en el aire: la nariz lo encuentra, la cabeza se va detrás y la cola se prende. Él ladea la cabeza, como preguntando; a ella se le da vuelta la veleta sola y mira para arriba."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .80, 3.52, 5.30); p = con(); ol = tramo(t, 1.70, 3.30, .18, .22); u = min(1, max(0, (t - 1.70)/1.60))
    gi = curva([(0, 0), (.40, 0), (.85, el(16, -14)), (1.35, el(17, -15)), (1.75, el(10, -8)), (2.5, el(-20, 20)), (3.2, el(-26, 25)), (3.75, el(-8, 8)), (4.2, 0), (6.0, 0)], t); la = el(-1, 1)*el(19, 0)*tramo(t, 4.05, 4.95, .16, .26) + 4*tramo(t, 5.2, 5.7, .2, .2); ve = el(0, 1)*tramo(t, 4.0, 5.1, .15, .30)
    mas(p, cadera=(.010*s, .009*b - .004, .022*ol), giro=(2.5*ol, .8*s, -.6*s), torso=(-2.0*b + .7 + 6*ol, gi*.16, .8*s), cabeza=(-1.1*b - 9*ol - 13*ve, gi*.84, 1.4*s2 + la), respira=1.45*b - .25, mirada=(.12*gi, -4*ol - 8*ve), parpadoD=.88*par + .10*ol, parpadoI=.88*par + .10*ol, cejaD=.10*ol + .12*(la != 0) + .12*ve, cejaI=.10*ol + .12*ve, sonrie=(.30*ol, .30*ol), boca=2*ve, asoma=(.030*ol, 0),
        manoI=mm(.003*s, .010*b, .004*s2), manoD=mm(.003*s, .008*b, .006*s2), orejaD=(0, 0, 12*campana(t, .62, .22) + 8*ol), orejaI=(0, 0, 12*campana(t, 4.1, .20) + 8*ol), cola=(3*b + 12*ol, 8*s, 0), colea=.85*tramo(t, 2.0, 4.85, .40, .60), veleta=curva([(0, 0), (3.85, 0), (4.35, 215), (4.65, 168), (4.95, 184), (5.3, 180), (5.55, 180), (6.0, 360)], t))
    olfa(p, t, 1.75, 3.25, 5.0, 5.0); return p
T_GUA = 1.60
APUNTA_C = dict(Q=(-.32*KB, 1.080, .34), f=(.16, .05, 1), a=(0, 1, 0), x2=X2)
SERIA = dict(parpadoD=.16, parpadoI=.20, cenoD=el(9, 7), cenoI=el(9, 7), cejaD=-.02, cejaI=-.02, pupila=.72, sonrie=(.15, .15), grune=(.05, .05))
def GU(**k):
    """En guardia: las patas abiertas, el arma a la altura del pecho con las dos manos, apuntando. La cola derecha: el perro marcó."""
    if 'manoI' in k and 'dosm' not in k: k['dosm'] = (0, X2, 0, 0, 1)
    return con(**{**dict(cadera=(-.010, -.100, 0), giro=(5, -14, 0), torso=(5, -6, 0), cabeza=(0, 8, el(-3, 3)), **SERIA, pieD=pie(.055, 0, .215, 0, 10), pieI=pie(-.085, 0, -.195, 7, -38), colaF=(.25, 0, 0, .20), cola=(22, 0, 0), orejaD=(4, 4, 0), orejaI=(4, 4, 0), **ar(**APUNTA_C)), **k})
def p_guardia(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.011*w, -.020*b, .008*w), giro=(0, 1.6*w, 0), torso=(1.5*b, 0, .7*w), cabeza=(-1.3*b, -1.6*w, 1.0*w), respira=1.2*b, cola=(3*b, 10*w, 8*math.sin(a + .8)), parpadoD=.6*campana(t, 1.10, .08), parpadoI=.6*campana(t, 1.10, .08), manoI=mm(.006*w, .012*b, .006*w), veleta=8*w); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)
ABIERTA = GARRA = lambda y=0.0, z=0.0, x=0.0, ci=.42: palma('D', (.430*KB + x, 1.080 + y, .540*KB + z), (-.16, .72, .67), (-.30, -.55, .78), ci, 'R', polo=(1.0, -.70, -.30), pulgar=.35)
for n_, v_ in dict(p_idle=p_idle, p_guardia=p_guardia, P0=P0, G0=G0, GU=GU, ABIERTA=ABIERTA).items(): setattr(C, n_, v_)
# ---- sin arma: los puños, que para eso es perro
def p_libre(t): p = p_idle(t); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); C._libre(p); mas(p, manoI=mm(-.006*s, .008*b, .012*s)); return p
def GL(**k): return C.GL(**k)
def p_guardia_libre(t): return C.p_guardia_libre(t)
C.p_libre = p_libre; L0, GL0 = C.L0, C.GL0

# ------------------------------------------------------------------------------ con las dos pistolas
def IP(**k):
    """Una apoyada junto al hombro, la otra colgando con el cañón al suelo."""
    return con(**{**dos((-.47*KB, 1.13, .30), (-.16, .97, .06), (.485*KB, .815, .165), (-.06, -.93, .36), (.10, .05, -1), (-.06, .36, .93), polo2=(1.0, -.2, -.7)), **k})
def p_idle_p(t):
    """Lo mismo que oliendo con la escopeta, y al final le da una vuelta a la pistola en el dedo, como quien no quiere la cosa."""
    q = p_idle(t); p = IP(); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); g = ps(t, 4.95, 5.45)
    for a in p:
        if a not in ('manoD', 'manoI', 'desliza', 'rueda', 'dosm', 'forma'): p[a] = q[a]
    mas(p, manoI=mm(.003*s, .010*b, .004*s), manoD=mm(.004*s, .008*b, .010*s)); gira_mano(p, 'manoD', 360*g if 0 < g < 1 else 0); return p
def gira_mano(p, l, an):
    """La pistola da la vuelta en el dedo del gatillo: gira sobre el eje que cruza el arma."""
    if abs(an) < .01: return p
    o = p[l]; a, f = uni(o[3:6]), uni(o[6:9]); R = eje_giro(cruz(f, a), rad(an)); e = E_['e']; k = l[-1]; RM = lambda a_, f_: M_(a_, cruz(f_, a_)) @ e.ma[k]['M'].T; c = o[:3] + RM(a, f) @ e.agarre[k]; a2, f2 = R @ a, R @ f; o[:3] = c - RM(a2, f2) @ e.agarre[k]; o[3:6], o[6:9] = a2, f2; return p
def GP(**k):
    """En guardia con las dos: una adelante, la otra más atrás y más alta."""
    return GU(**{**dict(giro=(5, -8, 0), torso=(5, -4, 0), cabeza=(0, 2, el(-3, 3)), **dos((-.235*KB, 1.215, .56*KB), (.07, .01, 1), (.285*KB, 1.045, .50*KB), (-.07, .03, 1), (.25, 1, 0), (-.25, 1, 0))), **k})
def p_guardia_p(t):
    q, p = p_guardia(t), GP(); a = TAU*t/T_GUA; b = .5 - .5*math.cos(a); w = math.sin(a)
    for k in ('cadera', 'parpadoD', 'parpadoI', 'respira', 'cola', 'veleta'): p[k] = q[k]
    mas(p, giro=(0, 1.6*w, 0), torso=(1.5*b, 0, .7*w), cabeza=(-1.3*b, -1.6*w, 1.0*w), manoI=mm(.006*w, .014*b, .006*w), manoD=mm(.006*w, .012*(1 - b), -.008*w)); return p
def I0(): return p_idle_p(0.0)
def GP0(): return p_guardia_p(0.0)
def en_pistolas(f, suelta_=False):
    """La misma postura de siempre con una pistola en cada puño: la que tuviera abierta se cierra."""
    def g(t):
        p = f(t); p['forma'][0] = 1.0; p['dosm'][0] = 0.0; p['basL'][0] = 0.0
        for l in 'DI': p['mano' + l][9] = 1.0
        return p
    return g

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, T_COR = C.T_CAM, C.T_COR; _cam, _cor = C.p_caminar, C.p_correr
def _paso(t):
    """Trota con la nariz adelante y la cola arriba; las orejas le barren la cara."""
    p = _cam(t); a = TAU*t/T_CAM; h = .5 + .5*math.cos(2*(a - TAU*.30)); mas(p, cabeza=(2.4*math.cos(2*a), 0, el(1.2, 2.2)*math.sin(a + .3)), torso=(3, 0, 0), giro=(0, 0, el(.8, 2.0)*math.sin(a)), nariz=-2.0*max(0, math.sin(4*a)), asoma=(.014, 0), veleta=14*math.sin(a), respira=.3*h); p['cola'][:] = (26 + 4*h, 18*math.sin(a + .5), 16*math.sin(a - .5)); p['sonrie'][:] = (.5, .5); return p, math.cos(a), h, math.sin(a + .45)
def p_caminar(t): p, c, h, st = _paso(t); p.update({k: np.atleast_1d(np.array(v, float)) for k, v in ar((-.505*KB + .012*st, 1.010 + .020*h, .335 - .030*c), (-.24, .955, .10 - .07*c), (.10, .05, -1)).items()}); return p
def p_caminar_libre(t): p = _paso(t)[0]; C._libre(p); p['manoI'][:] = C.espejo_(C._brazo(.5 + .40*math.cos(TAU*t/T_CAM))); return p
def _pone(p, d): p.update({k: np.atleast_1d(np.array(v, float)) for k, v in d.items()}); return p
def p_caminar_p(t): p, c, h, st = _paso(t); return _pone(p, dos((-.47*KB + .012*st, 1.120 + .020*h, .310 - .035*c), (-.18, .96, .12 - .08*c), (.500*KB, .830 + .012*h, .120 - .190*c), (-.06, -.93, .36 - .42*c), (.10, .05, -1), (-.06, .36 - .42*c, .93), polo2=(1.0, -.25, -.8)))
def _trote(t, **k):
    """Corre como corre un beagle: a saltitos, las orejas volando como alas y la cola derecha."""
    p = _cor(t, **k); a = TAU*t/T_COR; h = math.cos(2*TAU*(t/T_COR - .435)); p['alas'][:] = (el(.20, .30) + .10*h, -30 + 12*h, -14); p['orejaD'][:] = p['orejaI'][:] = (-30 - 16*h, 14 + 12*h, 0); mas(p, boca=5 + 2*h, cabeza=(-2, 0, 0), cadera=(0, .012*h, 0), veleta=-10*math.sin(a)); p['cola'][:] = (20 + 8*h, 8*math.sin(a + .5), 8*math.sin(a - .5)); p['sonrie'][:] = (.95, .95); p['cenoD'][0] = p['cenoI'][0] = 0; p['grune'][:] = 0; p['lengua'][:] = (.70, .55 + .30*h); p['tela'][:] = (.25, 60); return p, math.cos(a), h, math.sin(a + .55)
def p_correr(t, **k): p, c, h, st = _trote(t, **k); return _pone(p, ar((-.560*KB, 1.000 + .024*h, .250 + .060*c), (-.20, .62 + .05*c, .76), (.10, .76, -.62), polo=(1.0, -.50, -.65)))
def p_correr_libre(t): p = _trote(t)[0]; C._libre(p); p['manoI'][:] = C.espejo_(C._brazo(.5 + .62*math.cos(TAU*t/T_COR), .03)); return p
def p_correr_p(t): p, c, h, st = _trote(t); k = lambda s: dict(Q=(.470*KB, 1.000 + .030*h + .09*max(0, s), .150 + .270*s), f=(-.10, .18 + .26*s, 1), a=(0, 1, -.2)); I_, D = k(c), k(-c); return _pone(p, dos(V(-1, 1, 1)*V(*I_['Q']), V(-1, 1, 1)*V(*I_['f']), D['Q'], D['f'], I_['a'], D['a'], polo=(.8, -.3, -1.0), polo2=(.8, -.3, -1.0)))
C.p_caminar, C.p_caminar_libre, C.p_correr, C.p_correr_libre = p_caminar, p_caminar_libre, p_correr, p_correr_libre

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE, T_MON = C.T_SAL, C.T_AIR, C.T_ATE, C.T_MON; _AIRE, _MO = C.AIRE, C.MO
EN_AIRE = dict(Q=(-.600*KB, 1.130, .260), f=(-.26, .90, .34), a=(.10, .30, -.95))
def AIRE(**k): return _AIRE(**{**dict(alas=(.8, 14, 0), torso=(4, 0, 0), sonrie=(.9, .9), boca=10, cola=(18, 0, 0), orejaD=(-10, 46, 0), orejaI=(-10, 46, 0), veleta=40, **ar(**EN_AIRE, w='T', polo=(1.0, -.5, -.5)), manoD=palma('D', (.700*KB, 1.400, .170), (.70, .60, .35), (.10, -.80, .55), .10, 'T')), **k})
def AIRE_P(**k): return AIRE(**{**dos((-.640*KB, 1.330, .230), (-.72, .66, .20), (.640*KB, 1.330, .230), (.72, .66, .20), (.55, .60, -.55), (-.55, .60, -.55), w='T', polo=(1.0, -.5, -.5), polo2=(1.0, -.5, -.5)), **k})          # una a cada lado, como alitas
def MO(**k): return _MO(**{**dict(sonrie=(.7, .7), **ar((-.560*KB, .950, .330), (-.18, .95, .22), (.10, .22, -.97), w='T', polo=(1.0, -.6, -.4))), **k})
def MO_P(**k): return MO(**{**dos((-.500*KB, 1.050, .360), (-.14, .97, .16), (.190, .960, .500), (-.45, .30, .84), (.10, .16, -.98), (.30, .90, -.20), w='T', polo=(1.0, -.6, -.4), polo2=(1.0, -.4, -.5)), **k})
C.AIRE, C.MO = AIRE, MO
def _salto(AI, lleva_):
    a = con(cadera=(0, -.185, -.020), giro=(18, 0, 0), torso=(16, 0, 0), cabeza=(-10, 0, 0), parpadoD=.30, parpadoI=.30, alas=(.35, 30, -10), **lleva_(0)); b = con(cadera=(0, .060, .020), giro=(6, 0, 0), torso=(-6, 0, 0), cabeza=(-11, 0, 0), pieD=pie(.030, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.030, .030, -.120, 0, -14, 56, 0, .6), alas=(.7, -40, 12), orejaD=(-18, -4, 0), orejaI=(-18, -4, 0), boca=10, cejaD=.24, cejaI=.24, sonrie=(.8, .8), **lleva_(1))
    return claves([(0, a), (.10, b), (.18, con(b, alas=(.75, -34, 10))), (T_SAL, AI())])
def p_salto(): return _salto(AIRE, lambda i: dict(ar((-.56*KB, .98, .30), (-.18, .92, .30), (.1, .3, -.95), w='T'), manoD=palma('D', (.560*KB, .800, -.240), (.1, -.8, -.5), (-1, 0, 0), .4, 'T')) if i == 0 else dict(ar((-.60*KB, 1.18, .24), (-.20, .96, .16), (.1, .15, -.98), w='T'), manoD=palma('D', (.700*KB, 1.400, .240), (.50, .75, .35), (-.1, -.6, .7), .30, 'T')))
def p_salto_p(): return _salto(AIRE_P, lambda i: dos((-.50*KB, .88, -.14), (-.10, -.70, -.60), (.50*KB, .88, -.14), (.10, -.70, -.60), (-.1, -.6, .75), (.1, -.6, .75), w='T') if i == 0 else dos((-.62*KB, 1.28, .22), (-.50, .84, .20), (.62*KB, 1.28, .22), (.50, .84, .20), (.5, .5, -.6), (-.5, .5, -.6), w='T'))
def _flota(A_, t):
    """En el aire las orejas se le abren como alas y la capa aletea dos veces por vuelta."""
    T = T_AIR; a = TAU*t/T; w = math.sin(a); f = math.cos(2*a); p = A_(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoD=mm(.02*math.cos(a), .05*f, .03*math.sin(a + .7)), manoI=mm(-.015*math.cos(a), .02*f, 0), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 14*math.cos(a), 0), orejaD=(-4*f, 18*f, 0), orejaI=(-4*f, 18*f, 0), veleta=20*w); p['alas'][:] = (.8, -2 + 18*f, 6*math.sin(2*a)); return p
def p_aire(t): return _flota(AIRE, t)
def p_aire_p(t): return _flota(AIRE_P, t)
def _aterriza(AI, fin, lleva_):
    a = con(cadera=(0, -.265, -.040), giro=(20, 0, 0), torso=(18, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.090, 0, .090, 0, 24), pieI=pie(-.090, 0, -.090, 0, -24), parpadoD=.45, parpadoI=.45, boca=6, sonrie=(.6, .6), colaF=(.3, 0, 0, 0), cola=(26, 0, 0), orejaD=(0, 30, 0), orejaI=(0, 30, 0), alas=(.6, 20, 0), **lleva_); b = con(fin(), cadera=(-.020, .012, 0), torso=(-5, 2, -3), alas=(.2, -20, 0))
    return claves([(0, AI()), (.075, a), (.14, a), (.29, b), (T_ATE, fin())])
def p_aterriza(): return _aterriza(AIRE, P0, dict(ar((-.56*KB, .80, .36), (-.16, .95, .20), (.1, .2, -.97)), manoD=palma('D', (.480*KB, .560, .420), (.25, -.55, .80), (0, -1, .1), .2, 'R')))
def p_aterriza_p(): return _aterriza(AIRE_P, I0, dos((-.54*KB, .86, .28), (-.50, .10, .86), (.54*KB, .86, .28), (.50, .10, .86), (-.1, 1, 0), (.1, 1, 0)))
fx_aterriza, p_monta, p_monta_corre = C.fx_aterriza, C.p_monta, C.p_monta_corre
def _monta_con(f):
    def g(t):
        C.MO = MO_P
        try: return f(t)
        finally: C.MO = MO
    return g
p_monta_p, p_monta_corre_p = _monta_con(p_monta), _monta_con(p_monta_corre)

# ------------------------------------------------------------------------------ armarlo todo
REPOSO = C.REPOSO; REPOSO.update(i='Idle_p_loop', g='Guardia_p_loop')
C.EMPALMES = C.EMPALMES + (('Levanta_p', 'Caido_p_loop', None),); C.SIGUE['Cae_p'] = 'Caido_p_loop'
def base():
    return [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Idle_p_loop', T_IDLE, p_idle_p, None, 30, '-'), ('Guardia_p_loop', T_GUA, p_guardia_p, None, 30, '-'),
            ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Caminar_p_loop', T_CAM, p_caminar_p, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'), ('Correr_p_loop', T_COR, p_correr_p, None, 30, '-'),
            ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Salto_p', T_SAL, p_salto_p(), None, 30, '-'), ('Aire_p_loop', T_AIR, p_aire_p, None, 30, '-'), ('Aterriza_p', T_ATE, p_aterriza_p(), fx_aterriza, 30, ('-', 'i')),
            ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-'), ('Monta_p_loop', T_MON*2, p_monta_p, None, 30, '-'), ('Monta_corre_p_loop', .56, p_monta_corre_p, None, 30, '-')]
def lista():
    L = base()
    for n in ('beagle_pelea', 'beagle_gestos'):
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    return L
def clips(e, R):
    def T_(f, T):
        def g(t):
            e.tic, e.largo = t, T; p = f(t); w = suave(min(1.0, max(0.0, (float(p['dosm'][0]) - .55)/.40)))
            if w > 0: agarra(p, e, w)
            return p
        g.sola = f; return g
    def corta(f, T, si):
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, G_, np.asarray(s, float)*k) for n, (x, G_, s) in d.items()}
        return g
    return [(n, T, T_(f, T), corta(fx, T, not n.endswith('_loop') and n not in C.SIGUE), fps, u) for n, T, f, fx, fps, u in lista()]
C.clips = clips
def parpadea(p):
    """El párpado, al bajar, se levanta un poquito (hasta 3,5 %) para pasar por encima de la pupila y su brillo: con ojos tan grandes se asomaban."""
    for l in 'DI':
        if 'Parpado' + l not in p or 'Pupila' + l not in p: continue
        a = math.degrees(math.acos(max(-1, min(1, (np.trace(np.asarray(p['Parpado' + l]['r'], float)) - 1)/2)))); k = suave((a - 15)/25); p['Parpado' + l]['s'] = np.ones(3)*(1 + .035*k); p['Pupila' + l]['s'] = np.asarray(p['Ojo' + l].get('s', 1.0), float)*np.ones(3)
    return p
def animar(m, *a, **k):
    r = C.animar(m, *a, **k); m.clips[:] = [(c[0], c[1], (lambda g: (lambda t: parpadea(g(t))))(c[2]), *c[3:]) for c in m.clips]; return r
preparar = C.preparar
