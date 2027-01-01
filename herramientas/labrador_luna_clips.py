"""Animaciones del Labrador jugable: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en labrador_luna_huesos.py; los golpes de todos y
las habilidades del Chamán, en labrador_luna_pelea.py; las del Brujo, en labrador_luna_brujo.py; las del Rastreador, en labrador_luna_rastro.py; lo que siente y hace cuando
nadie lo mira, en labrador_luna_gestos.py.

Quién es: el brujo que se comió un pedazo de luna, y quedó con hambre. Todo lo huele, todo lo prueba y todo lo que tiene está mordido. Es pesado y fuerte: se bambolea al
caminar, con la nariz pegada al rastro, y cuando corre va detrás de la luna de su propio báculo, que lleva adelante como una zanahoria. Salta con la boca abierta, por si esta vez
la alcanza. Se relame por los dos lados, y la cola es un garrote que lo delata siempre.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (el báculo plantado), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia_libre; y los del Rastreador, 'i' = Idle_r y 'r' =
Guardia_r. Los nombres sin apellido son los del juego; con «_r» van los mismos con el trabuco: el juego los pone en lugar de los de siempre (personaje_vivo.gd).

Las posturas se escriben con las medidas del Golden (HOMBRO a 1,29, CADERA a 0,77) y labrador_luna_traduce.py las pasa a este cuerpo.
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
import labrador_luna_huesos as H
from labrador_luna_huesos import *
from labrador_luna_copias import copia, COPIAS
from labrador_luna_traduce import KE
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido
GC = copia('golden_retriever_clips', golden_retriever_huesos=H, golden_retriever_copias=COPIAS); CL = GC.CL               # el oficio: agarrar, plantar, hornear
E_, _FI, mm, palma, puño, en_cab, en_hoja, palma_c, junta, fijo, nace, espejo_, menea, jadea = (getattr(GC, n) for n in ('E_', '_FI', 'mm', 'palma', 'puño', 'en_cab', 'en_hoja', 'palma_c', 'junta', 'fijo', 'nace', 'espejo_', 'menea', 'jadea'))
def espada(Q, eje, filo=None, **k):
    """Como la de todos, pero la luna del báculo mira justo hacia donde se le pide: la mordida tiene su lado."""
    r = CL.espada(Q, eje, None, **k)
    if filo is not None: d1, a = np.array(r['manoI'][6:9], float), uni(np.array(eje, float)); f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); r['rueda'] = math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f)))
    return r
S_ = lambda t, T, f=0.0: math.sin(TAU*(t/T + f))

# ------------------------------------------------------------------------------ los reposos
Q_B, A_B, BAS, SIN_BAS, PTA, SIN_PTA = GC.Q_B, GC.A_B, GC.BAS, GC.SIN_BAS, GC.PTA, GC.SIN_PTA
def EN_BASTON(y=0.0, **k): return GC.EN_BASTON(y, **k)
BARRIGA = ((.150, .905, .385), (-.90, -.10, .38), (-.20, -.10, -1))                                                     # la pata en la barriga: ahí vive el hambre
def panza(x=0.0, y=0.0, z=0.0, w='C', cierra=.06): return palma('D', (BARRIGA[0][0] + x, BARRIGA[0][1] + y, BARRIGA[0][2] + z), BARRIGA[1], BARRIGA[2], cierra, w, polo=(1.0, -.30, -.25))
SUELTA_D, SUELTA = GC.SUELTA_D, GC.SUELTA
BASE = dict(cadera=(-.018, -.030, 0), giro=(0, 0, -1.4), torso=(2, 0, 1.8), cabeza=(-2, 0, 2), boca=0, lengua=(0, 0), sonrie=(.80, .80), parpadoD=.06, parpadoI=.06, cejaD=.04, cejaI=.04, cenoD=-4, cenoI=-4, pieD=pie(.055, 0, .050, 0, 20), pieI=pie(-.045, 0, -.020, 0, -22), manoD=SUELTA_D, manoI=mano((-.72, .90, .18), (.18, .10, .98), (.10, -.98, .14), .9), espL=BAS, pta=PTA, colaF=(.30, 0, 0, 0), **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'lengua', 'espL', 'pta', 'colaF')})
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
def QUI(p=None, **k):
    """La postura de reposo con la mano ya en el báculo y la otra en la barriga (hace falta el esqueleto para calcularlas)."""
    q = con(p); q['manoI'][:] = EN_BASTON(); q['manoD'][:] = panza(); return con(q, **k)
SERIO = dict(boca=0, lengua=(0, 0), sonrie=(.05, .05), cenoD=19, cenoI=19, cejaD=-.07, cejaI=-.07, parpadoD=.24, parpadoI=.24, relame=(0, 0), alza=(0, 0))      # cuando va en serio
FELIZ = dict(boca=20, lengua=(.95, .75), sonrie=(1, 1), cejaD=.09, cejaI=.09, cenoD=-6, cenoI=-6)
ANTOJO = dict(alza=(1, 1), pupila=1.0, cejaD=.11, cejaI=.11, cenoD=-9, cenoI=-9, parpadoD=-.06, parpadoI=-.06)          # vio comida
def se_relame(p, t, t0, lados='DI', dura=.46):
    """La lengua sale por una comisura, da la vuelta y se guarda; y después, por la otra."""
    r = {l: campana(t, t0 + dura*(.5 + .92*i), dura*.27) for i, l in enumerate(lados)}; D, I = r.get('D', 0), r.get('I', 0); k = max(D, I); mas(p, relame=(D, I), boca=4.5*k, cabeza=(-2.5*k, 2.5*(D - I), 3.0*(I - D)), sonrie=(.25*D, .25*I), parpB=(.35*k, .35*k)); return p
def olfatea(p, t, k, hz=3.2):
    """Tres olfateadas cortas: la nariz, los bigotes y la cabeza que avanza a tironcitos."""
    w = .5 + .5*math.sin(TAU*t*hz); mas(p, olfatea=k, vuela=t*hz*.5, asoma=(.030*k + .012*k*w, .006*k*w), cabeza=(-1.6*k*w, 0, 0), respira=.5*k*w, bigoteD=(0, 5*k*w, 0), bigoteI=(0, 5*k*w, 0)); return p

T_IDLE = 6.0
def p_idle(t):
    """Una pata en la barriga y la otra en el báculo. Algo huele rico: se le paran las orejas, lo busca con la nariz y se relame por los dos lados. No era nada. Le suena la guata."""
    T = T_IDLE; b = aire(t, T/2, .45); s = S_(t, T); s2 = S_(t, T/2, .1); par = parpadeo(t, .50, 2.62, 5.45); h = tramo(t, .95, 2.60, .22, .40); g = tramo(t, 2.30, 3.95, .25, .30); z = tramo(t, 4.10, 5.35, .22, .30); go = z*(.5 - .5*math.cos(TAU*(t - 4.30)*2.6)); p = QUI()
    gi = curva([(0, 0), (.55, 0), (1.05, -20), (1.60, -23), (2.30, 17), (3.70, 19), (4.25, 5), (5.2, 3), (6.0, 0)], t); ca = curva([(0, 0), (.8, 0), (1.15, -9), (2.2, -10), (2.7, -3), (3.9, -2), (4.35, 17), (5.15, 17), (5.6, 2), (6.0, 0)], t); ml = curva([(0, 0), (.6, 0), (.95, -8), (1.7, -5), (2.15, 8), (3.6, 4), (4.3, 0), (6.0, 0)], t)
    mas(p, cadera=(.012*s, .011*b - .004, 0), giro=(0, .9*s, .9*s), torso=(-2.0*b + .8 + 3*z, gi*.16, -1.2*s), cabeza=(ca - 1.0*b, gi, 1.8*s2 + 7*g), respira=1.3*b - .2 + .6*go, mirada=(ml, 2*h - 7*z), parpadoD=.95*par + .10*z, parpadoI=.95*par + .10*z, alza=(.95*max(h, .8*g), .95*max(h, .55*g)), pupila=.38*max(h, g), cejaD=.07*max(h, g), cejaI=.07*max(h, g) + .05*z, cenoD=-6*z, cenoI=-6*z, boca=.6*h, sonrie=(-.3*h + .2*g - 1.0*z, -.3*h + .2*g - 1.0*z),
        manoD=mm(.010*go, .034*go*math.sin(TAU*t*2.6), .016*go), gola=.03*b, cola=(8*max(h, g) - 14*z, 0, 0), manoI=mm(0, .004*b, 0))
    olfatea(p, t, h); se_relame(p, t, 2.75); menea(p, t, .40 + .60*g - .34*z, 2.0, 24, 2.6); return p

T_GUA = 1.60
G_BAS = dict(Q=(-.540, 1.000, .400), eje=(-.24, .95, .18), filo=(.25, 0, 1))
PIDE = ((.490, .930, .590), (-.10, .16, .98), (-.05, 1, -.10))                                                          # la palma para arriba: «mi parte»
def GU(**k):
    """En guardia: plantado como un toro, el báculo a un lado y la otra pata extendida, con la palma para arriba. Hasta para pelear pide su porción."""
    return con(**{**dict(cadera=(0, -.115, -.010), giro=(6, -18, 0), torso=(10, -4, 0), cabeza=(0, 2, -2), pieD=pie(.085, 0, .195, 0, 16), pieI=pie(-.105, 0, -.185, 4, -38), gola=.14, grune=(.30, .30), cola=(8, 0, 0), espL=SIN_BAS, pta=SIN_PTA, manoD=palma('D', *PIDE, .28, 'R', polo=(1.0, -.6, -.35)), **SERIO), **espada(**G_BAS, polo=(1.0, -.35, -.55)), **k})
def p_guardia(t):
    """Se hamaca con todo su peso, resopla por la nariz y los dedos le hacen «dame, dame»."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.018*w, -.022*b, .006*w), giro=(0, 1.6*w, 1.2*w), torso=(1.8*b, 0, -1.0*w), cabeza=(-1.6*b, -1.6*w, 1.2*w), respira=1.4*b, gola=.05*b, nariz=-3*campana(t, .80, .14), cola=(3*b, 15*w, 7*math.sin(a - .9)), parpadoD=.70*campana(t, 1.15, .08), parpadoI=.70*campana(t, 1.15, .08), manoD=(.010*w, .012*b, .008*w, *[0]*6, .30*(.5 - .5*math.cos(2*a)), *[0]*7), manoI=mm(.008*w, .014*b, .006*w)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: los mismos reposos con las manos libres
NADA_ = GC.NADA_
def _patitas(): return dict(manoD=panza(.02, 0, 0), manoI=palma('I', (-.160, .890, .385), (.90, -.10, .38), (.20, -.10, -1), .06, 'C', polo=(1.0, -.30, -.25)))
def LIB(**k): return con(**{**NADA_, **_patitas(), **k})
def _libre(p, **k):
    for a, v in {**NADA_, **k}.items(): p[a][:] = v
    return p
def p_libre(t):
    """Con las dos patas en la barriga."""
    p = p_idle(t); b = aire(t, T_IDLE/2, .45); z = tramo(t, 4.10, 5.35, .22, .30); w = math.sin(TAU*t*2.6); q = _patitas(); _libre(p, **q); mas(p, manoD=mm(0, .006*b + .030*z*w, .006*b), manoI=mm(0, .006*b - .030*z*w, .006*b)); return p
PU_D, PU_I = ((.330, 1.080, .540), (-.30, .60, -.72), (-.20, .78, .55)), ((-.350, 1.110, .420), (.30, .62, -.72), (.15, .78, .60))
def GL(**k):
    """En guardia sin arma: los puños arriba, como el boxeador que es más ancho que el ring."""
    return con(GU(), **{**NADA_, **dict(manoD=puño('D', *PU_D, polo=(1.0, -.6, -.2)), manoI=puño('I', *PU_I, polo=(1.0, -.6, -.2))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', *NADA_): p[k] = q[k]
    mas(p, manoD=mm(.012*w, .020*b, .020*w), manoI=mm(.010*w, .024*(1 - b), -.020*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .92, .350                                                                                                # la misma velocidad que todos: 1,0 bloque por segundo, sin contar su porte
T_COR, A_COR = .58, .385                                                                                                # y 3,0
_pasos = GC._pasos
def camina(t, **k):
    """El cuerpo al caminar, sin los brazos: se bambolea con todo su peso, con la nariz abajo, siguiendo un rastro que cruza de lado a lado."""
    T = T_CAM; u = t/T; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); p = con(**{**dict(cadera=(0, -.052, 0), giro=(4, 0, 0), torso=(5, 0, 0), cabeza=(7, 0, 0), espL=SIN_BAS, pta=SIN_PTA, colaF=(.55, 0, 0, 0)), **k}); _pasos(p, u, A_CAM, .115, .61, 24, 0, .034, 13, 11)
    mas(p, cadera=(.046*st, .030*h, 0), giro=(0, -8*c, 5.4*st), torso=(1.4*h, 12*c, -7.0*st), cabeza=(-2.0*h, 7*math.sin(a + .2), 3.4*st), respira=.6*h, gola=.03*h, viento=.45, orejaD=(0, -5*h, 0), orejaI=(0, -5*h, 0), parpadoD=.8*campana(t, .55, .07), parpadoI=.8*campana(t, .55, .07), cola=(4*h, 0, 0)); olfatea(p, t, .75, 4/T); menea(p, t, .75, 1/T, 27, 0); return p, u, c, h, st
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso, pesado y suelto: k = 0 atrás, 1 adelante."""
    c = mz(V(.600 + abre, .840, -.200), V(.420, .980, .480), k); a = mz(V(-.20, .55, .80), V(-.35, .62, -.70), k); d = mz(V(-.05, -.75, .66), V(-.30, .62, .72), k); return puño('D', c, a, d, 'T', polo=(.85, -.30, -1.0))
def p_caminar(t):
    """El báculo le hace de tercera pata: se apoya en él a cada paso."""
    p, u, c, h, st = camina(t); v = (u + .02) % 1.0; ap = .56
    if v < ap: z, y = mz(A_CAM*.74, -A_CAM*.74, v/ap), 0.0
    else: q = (v - ap)/(1 - ap); z, y = mz(-A_CAM*.74, A_CAM*.74, suave(q)), .120*math.sin(math.pi*q)
    pu = V(-.820, .012 + y, .340 + z); ma = V(-.735, 0, .320 + z*.34); ej = uni(V(ma[0] - pu[0], math.sqrt(max(.01, .902**2 - (ma[0] - pu[0])**2 - (ma[2] - pu[2])**2)), ma[2] - pu[2])); Q = pu + ej*.902; m_ = espada(tuple(Q), tuple(ej), (.3, 0, 1), d=(.30, -.10, .95), polo=(1.0, -.45, -.75))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _brazo(.5 - .46*c); return p
def p_caminar_libre(t): p, u, c, h, st = camina(t); return _libre(p, manoD=_brazo(.5 - .46*c), manoI=espejo_(_brazo(.5 + .46*c)))
def corre(t, **k):
    """El cuerpo al correr: la cabeza estirada hacia la comida, la lengua para un lado y las orejas que le aplauden."""
    T = T_COR; u = t/T; a = TAU*u; c = math.cos(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(**{**dict(cadera=(0, -.075, -.010), giro=(13, 0, 0), torso=(10, 0, 0), cabeza=(-6, 0, 0), asoma=(.045, 0), boca=21, lengua=(.95, .25), sonrie=(1, 1), parpadoD=-.03, parpadoI=-.03, cejaD=.08, cejaI=.08, cenoD=-5, cenoI=-5, pupila=1.0, espL=SIN_BAS, pta=SIN_PTA), **k}); _pasos(p, u, A_COR, .28, .35, 36, 4, .030, 9, 28)
    mas(p, cadera=(.030*st, .058*h, 0), giro=(1.8*h, -11*c, 5.0*st), torso=(-3.4*h, 18*c, -6.4*st), cabeza=(2.0*h, 0, 2.4*st), respira=.5 + .5*h, boca=5*h, lengua=(.06*h, .24*h), gola=.05 + .05*h, colaF=(-.15, 0, 0, .75), cola=(9 + 6*math.sin(2*a + 1.2), 11*math.sin(a + 1.0), 8*math.sin(a - .4)), viento=1.1, tela=(.30, 46), orejaI=(5*h, -18 - 20*h, 0), orejaD=(5*h, -18 - 20*h, 0), nariz=1.0*h); return p, u, c, h, st
def p_correr(t):
    """Lleva la luna del báculo adelante, como una zanahoria, y corre detrás de ella. Nunca la ha alcanzado."""
    p, u, c, h, st = corre(t); m_ = espada((-.560, .930 + .030*h, .300 - .050*c), (.05 + .03*st, .66 + .03*h, .75), (.25, -.60, .70), d=(.25, -.55, .55), polo=(1.0, -.25, -.75))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _brazo(.5 - .62*c, .02); return p
def p_correr_libre(t): p, u, c, h, st = corre(t); return _libre(p, manoD=_brazo(.5 - .62*c, .02), manoI=espejo_(_brazo(.5 + .62*c, .02)))

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .50
def aire_(**k):
    """En el aire, con la boca abierta: a ver si esta vez la alcanza."""
    return con(**{**dict(cadera=(0, .030, 0), giro=(4, 0, 0), torso=(-4, 0, 0), cabeza=(-20, 0, 0), asoma=(.030, .025), parpadoD=-.06, parpadoI=-.06, cejaD=.12, cejaI=.12, cenoD=-7, cenoI=-7, sonrie=(1, 1), boca=32, lengua=(.45, .2), pupila=1.0, pieD=pie(.050, .225, .150, 0, 16, 24, 0, 1), pieI=pie(-.050, .120, -.110, 0, -16, 44, 0, 1), gola=.10, colaF=(.45, 0, 0, .25), cola=(12, 0, 0), orejaD=(0, -42, 0), orejaI=(0, -42, 0), falda=.5, espL=SIN_BAS, pta=SIN_PTA), **k})
A_BAS = dict(Q=(-.560, 1.330, .330), eje=(-.06, .84, .54), filo=(.2, -.5, .8))
def AIRE(**k): return aire_(**{**dict(manoD=palma('D', (.420, 1.690, .460), (.05, .86, .50), (-.45, -.20, .85), .22, 'T', polo=(1.0, -.2, -.3))), **espada(**A_BAS, polo=(1.0, -.3, -.4)), **k})
AGACHA = dict(cadera=(0, -.185, -.020), giro=(17, 0, 0), torso=(13, 0, 0), cabeza=(-12, 0, 0), asoma=(0, 0), boca=6, orejaD=(0, 0, 0), orejaI=(0, 0, 0), falda=0, pieD=pie(.060, 0, .060, 0, 18), pieI=pie(-.060, 0, -.050, 0, -20), colaF=(0, 0, 0, 0))
ESTIRA = dict(cadera=(0, .060, .020), giro=(3, 0, 0), torso=(-8, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.030, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.030, .030, -.120, 0, -14, 56, 0, .6), cola=(-8, 0, 0), orejaD=(0, 10, 0), orejaI=(0, 10, 0))
def salta(A):
    """El juego ya lo está subiendo: se estira entero y enseguida encoge las patas. A: cómo va en el aire con lo que lleva."""
    return claves([(0, A(**AGACHA)), (.09, A(**ESTIRA)), (.20, A(**ESTIRA)), (T_SAL, A())])
def p_salto(): return salta(AIRE)
def flota(A, t):
    a = TAU*t/T_AIR; w = math.sin(a); p = A(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), boca=-9*(.5 + .5*math.cos(2*a)), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 14*math.cos(a), 0), orejaD=(0, 9*math.cos(2*a), 0), orejaI=(0, 9*math.cos(2*a), 0), lengua=(0, .10*math.cos(2*a))); return p
def p_aire(t): return flota(AIRE, t)
CAE_ = dict(cadera=(-.010, -.300, -.050), giro=(20, 0, 0), torso=(20, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.105, 0, .060, 0, 28), pieI=pie(-.095, 0, -.040, 0, -30), parpadoD=.75, parpadoI=.75, boca=4, lengua=(0, 0), infla=.5, cola=(20, 0, 0), orejaD=(0, 16, 0), orejaI=(0, 16, 0), alza=(0, 0), pupila=.62, falda=0)
def p_aterriza():
    """Cae con todo: tiembla el piso, se le inflan los cachetes y suelta el aire de una."""
    g = QUI(**{**CAE_, 'manoD': palma('D', (.640, .860, .300), (.60, -.25, .75), (0, -1, .1), .1, 'R')}); g['manoI'][:] = EN_BASTON(.02); m1 = con(AIRE(), cadera=(0, -.03, 0), giro=(9, 0, 0), cabeza=(-8, 0, 0), falda=0, **espada((-.740, 1.040, .360), (-.16, .96, .10), (.3, 0, 1), polo=(1.0, -.3, -.5)))
    return claves([(0, AIRE()), (.045, m1), (.090, g), (.165, g), (.34, QUI(cadera=(-.010, .010, 0), torso=(-4, 0, 0), boca=9)), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .075, V(.24, .04, .14), 4, .80, .42, base=0, abre=.55), polvo(t, .075, V(-.24, .04, -.06), 4, .80, .42, base=4, abre=.55))
T_MON = 1.2
def monta_(**k):
    """El cuerpo montado: las patas en V. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.520, -.050), giro=(-5, 0, 0), torso=(8, 0, 0), cabeza=(-3, 0, 1), pieD=pie(.300, .030, .400, 0, 38, -58), pieI=pie(-.300, .030, .400, 0, -38, -58), colaF=(.35, 0, 0, 0), cola=(4, 0, 0), espL=SIN_BAS, pta=SIN_PTA), **k})
RIENDA = lambda: puño('D', (.170, .930, .520), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5))
def MO(**k): return monta_(**{**dict(manoD=RIENDA()), **espada((-.560, .960, .430), (-.30, .94, .10), (.6, 0, .8), w='T', polo=(1.0, -.6, -.5)), **k})
def trota(M, t):
    T = T_MON*2; b = aire(t, T/2, .45); s = seno(t, T); p = M(); mas(p, torso=(-2*b, 0, 1.4*s), cabeza=(-1.0*b, 7*s, 1.6*s), respira=1.0*b, parpadoD=.9*parpadeo(t, 1.9), parpadoI=.9*parpadeo(t, 1.9)); se_relame(p, t, .55, 'D' if s > 0 else 'D'); menea(p, t, .8, 5/T, 24, 0); return p
def p_monta(t): return trota(MO, t)
def galopa(M, t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = M(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), viento=3.0, **FELIZ); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, .018*h, 0), manoI=(0, .02*h, 0, 0, .05*h, .05*h, *[0]*11), gola=.08 + .05*h, cola=(9*math.sin(a + 1), 8*h, 0), lengua=(0, .20*h), orejaD=(0, -30 - 12*h, 0), orejaI=(0, -30 - 12*h, 0)); return p
def p_monta_corre(t): return galopa(MO, t)

# ------------------------------------------------------------------------------ los clips del Golden que se reusan reciben sus reposos y sus maneras, no las del Golden
for _n in ('con', 'mas', 'claves', 'espada', 'BASE', 'QUI', 'SERIO', 'FELIZ', 'T_IDLE', 'p_idle', 'T_GUA', 'G_BAS', 'GU', 'p_guardia', 'P0', 'G0', '_patitas', 'LIB', '_libre', 'p_libre', 'GL', 'p_guardia_libre', 'L0', 'GL0', 'T_CAM', 'A_CAM', 'T_COR', 'A_COR', 'camina', '_brazo', 'p_caminar', 'corre', 'p_correr', 'T_SAL', 'T_AIR', 'T_ATE', 'aire_', 'AIRE', 'AGACHA', 'ESTIRA', 'salta', 'flota', 'p_aterriza', 'fx_aterriza', 'monta_', 'MO', 'trota', 'galopa'): setattr(GC, _n, globals()[_n])
CL.con, CL.mas, CL.claves = con, mas, claves

# ------------------------------------------------------------------------------ armarlo todo
OTROS = ('labrador_luna_pelea', 'labrador_luna_brujo', 'labrador_luna_rastro', 'labrador_luna_gestos')
DEL_RASTREADOR, DEL_CHAMAN = set(), set()                                                                               # sus habilidades: las anota cada archivo
def clase_de(n): n = n.replace('_loop', ''); return 'rastreador' if n.endswith(('_r', '_p')) or n in DEL_RASTREADOR else 'chaman' if n in DEL_CHAMAN else 'brujo'
def _otros():
    import importlib; L = []
    for n in OTROS:
        try: L.append(importlib.import_module(n))
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    return L
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for q in _otros(): L += q.clips()
    try: import labrador_luna_despeja as DES
    except ModuleNotFoundError as q:
        if 'despeja' not in str(q): raise
        DES = None
    def T_(n, f, T):
        cl_ = clase_de(n)
        def g(t):
            e.tic, e.dura, e.clase, e.clip = t, T, cl_, n.replace('_loop', ''); p = f(t); return p if DES is None or DES.APAGADO() else DES.aplica(p, DES.en(n, t), e.viejo)
        g.sola = f; return g
    def crece(f, p):
        """Los efectos se calculan en el esqueleto viejo y de ahí pasan a este cuerpo: lo que sale de la mano sigue saliendo de la mano."""
        if f is None: return None
        def g(t, W, pos):
            M, W1, pos1 = e.pasa(p(t), W, pos); return {n: (M(x), g_, np.asarray(s, float)*KE) for n, (x, g_, s) in f(t, W1, pos1).items()}
        return g
    def corta(f, T, si):
        """Los efectos se apagan antes de que termine la animación: nada queda en el aire."""
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, g_, np.asarray(s, float)*k) for n, (x, g_, s) in d.items()}
        return g
    return [(n, T, F_, corta(crece(fx, F_), T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L for F_ in (T_(n, f, T),)]
def esqueleto(m, R):
    """El esqueleto de ahora; los agarres se escriben con las medidas del viejo (labrador_luna_traduce.py)."""
    e = H.esqueleto(m, R); E_.update(e=e.viejo, R=e.viejo.R, m=m, nuevo=e); return e
def preparar(m, R): e = esqueleto(m, R); return e, CL.inercia(m, e, R)
SIGUE = CL.SIGUE; REPOSO = CL.REPOSO = {'I': 'Idle_loop', 'G': 'Guardia_loop', 'L': 'Libre_loop', 'K': 'Guardia_libre_loop', 'i': 'Idle_r_loop', 'r': 'Guardia_r_loop'}; CL.clips = clips; CL.esqueleto = esqueleto; CL.preparar = preparar; posar = CL.posar
def _hornea(L):
    """La toga y la capa no se calculan en los clips del Rastreador, que no las lleva; la capa, tampoco en los del Chamán."""
    cs = {clase_de(n) for n in L}; H.Falda.quieto = cs == {'rastreador'}; H.Capa.quieto = 'brujo' not in cs; g = CL._G; m, R = g['m'], g['R']; e = esqueleto(m, R); ine = CL.inercia(m, e, R); base = g['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in L:
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); CL._FI.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, g['escala'], sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if SIGUE.get(n) in g['faltan']: n2 = SIGUE[n]; _, T2, f2, fx2, fps2, _ = T_[n2]; m.clips.clear(); q = hornear(m, e, ine, n2, T2, f2, fps2, fx2, g['escala'], sigue=True, calienta=T2*2); out.append((n2, T2, q, fps2))
    return out
def _guardados(L, reparte):
    """LAB_BASES=carpeta: para probar rápido, los reposos se guardan y no se vuelven a calcular mientras no cambien el esqueleto ni este archivo."""
    import os, pickle, hashlib; d = os.environ.get('LAB_BASES')
    if not d: return reparte(L)
    a = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(b''.join(open(os.path.join(a, f'labrador_luna_{q}.py'), 'rb').read() for q in ('clips', 'huesos', 'vivo', 'traduce', 'rastro') if os.path.exists(os.path.join(a, f'labrador_luna_{q}.py')))).hexdigest()[:10]; f = os.path.join(d, f'bases_{h}.pkl')
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = reparte(L); pickle.dump(r, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f); return r
def animar(m, R, escala, solo=None, procesos=4):
    """Lo mismo que hace el de todos, repartido en más procesos. solo: nada más que esos clips (y los reposos, de donde salen todos)."""
    from multiprocessing import get_context
    g = CL._G; e = esqueleto(m, R); todos = [(q[0], q[1]) for q in clips(e, R)]; hay = {n for n, _ in todos}; BA = [n for n in REPOSO.values() if n in hay]; falta = [(n, T) for n, T in todos if solo is None or n.replace('_loop', '') in solo or n in BA]; g.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta})
    def reparte(L):
        with get_context('fork').Pool(procesos) as po: return {n: (T, z, fps) for h in po.imap_unordered(_hornea, [[n] for n, T in sorted(L, key=lambda q: -q[1])]) for n, T, z, fps in h}
    import pano; pano._lib() if hasattr(pano, '_lib') else None
    R0 = _guardados([q for q in falta if q[0] in BA], reparte); ine = CL.inercia(m, e, R)
    for a, n in REPOSO.items():
        if n in R0: g['base'][a] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in R0[n][1][0].items() if k in ine.sueltas}
    m.clips.clear(); H_ = reparte([(n, T) for n, T in falta if n not in BA and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in g['faltan'])]); H_.update(R0)
    for n, T in falta: T, z, fps = H_[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e
