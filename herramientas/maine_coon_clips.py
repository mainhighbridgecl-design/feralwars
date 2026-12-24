"""Animaciones del Maine Coon jugable: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en maine_coon_huesos.py;
los golpes y las habilidades, en maine_coon_pelea.py; las emociones y las gracias, en maine_coon_gestos.py.

Quién es: le contaron que viene de los leones y se lo creyó. En público es un rey: pecho afuera, el mandoble al hombro y media sonrisa. Cuando cree que
nadie lo mira, es un gatito enorme.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (el mandoble al hombro), 'G' = Guardia (a dos manos), 'L' = Libre (sin arma), 'M' = montado.
Medidas en unidades del modelo (por ESCALA para el mundo). El corredor del juego va a 3 bloques por segundo.
"""
import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from maine_coon_huesos import *
import bipedo
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido

E_ = {}
# la mano derecha con el mandoble al hombro: la hoja descansa de plano ENCIMA de la hombrera (a un centímetro, sin tocarla) y el mango queda delante. RUEDA la pone de plano
AL_HOMBRO, RUEDA = mano((-.5158, 1.1004, .5651), (-.2030, .6652, -.7186), (.5933, .6674, .4502), 1.0, 'T', polo=(.971, -.63, -.20)), 47.04
CINTURA = mano((.442, .950, .066), (-.10, .35, .95), (-.86, -.28, .42), .85, 'T', polo=(1.0, .10, -.75))          # y la izquierda en la cintura
BASE = dict(cadera=(-.035, -.030, 0), giro=(-1, 7, 2.6), torso=(-3, 2, -4.4), cabeza=(-3, 0, 2), parpadoD=.0, parpadoI=.07, cejaD=.12, cejaI=.02, cenoD=-7, cenoI=-3, sonrie=(.75, .25), pieD=pie(.075, 0, .075, 0, 24), pieI=pie(-.030, 0, -.045, 0, -20), manoD=CINTURA, manoI=AL_HOMBRO, **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'rueda')}, rueda=RUEDA)
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)                                                                      # corre una mano sin girarla
FR = V(0, 0, 1)

# ------------------------------------------------------------------------------ manos: el mandoble se pide por donde tiene que quedar, y las manos lo buscan
HOM = {'D': V(.345, 1.330, 0), 'I': V(-.345, 1.330, 0)}
def _dedos(l, Q, eje, d):
    """Hacia dónde siguen los dedos de la mano l si agarra en Q: como sigue el antebrazo, cruzado con el mango."""
    sg = 1 if l == 'D' else -1; f = np.array(d, float) if d is not None else Q - (HOM[l] + V(sg*.20, -.24, -.05)); f = f - eje*np.dot(f, eje); return uni(f) if np.linalg.norm(f) > .03 else marco(eje)[0]
def espada(Q, eje, filo=None, u2=None, ug=0.0, uq=0.0, d=None, d2=None, w='R', polo=(.95, -.60, -.45), polo2=(.95, -.60, -.45)):
    """El mandoble con el punto uq del mango en Q, la punta hacia `eje` y el filo hacia `filo`. La mano derecha lo agarra en ug y la izquierda (si u2) en u2.
    u va de -0,34 (pomo) a 1,83 (punta); dos manos juntas caben en 0,10 y -0,12."""
    e = E_['e']; Q, a = np.array(Q, float), uni(np.array(eje, float)); Q1 = Q + a*(ug - uq); d1 = _dedos('I', Q1, a, d); RM = M_(a, cruz(d1, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q1 - RM @ e.agarre['I'], a, d1, 1.0, w, polo), desliza=-ug, rueda=0.0)
    if filo is not None: f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); an = math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f))); r['rueda'] = an - 180*round(an/180)          # tiene dos filos: el que quede más cerca
    r['dosm'] = (0, -.115, 0, 0, 1)
    if u2 is not None: Q2 = Q + a*(u2 - uq); dd = _dedos('D', Q2, a, d2); RM = M_(a, cruz(dd, a)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], a, dd, 1.0, w, polo2); r['dosm'] = (1, u2, *dd)          # la izquierda sigue al mango (maine_coon_despeja.agarra)
    return r
def dos(Q, eje, filo=None, **k): return espada(Q, eje, filo, u2=-.115, ug=.105, **k)                                   # a dos manos
def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); a = cruz(d, n) if l == 'I' else cruz(n, d); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)
def puño(l, c, a, d, w='R', polo=(1.0, -.5, -.3)):
    """El puño cerrado con el centro en c, el pulgar hacia a y los nudillos hacia d."""
    e = E_['e']; a = uni(np.array(a, float)); d = np.array(d, float); d = uni(d - a*np.dot(d, a)); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, 1.0, w, polo)
def boca_(W, pos, y=-.16, z=.46): return en_cab(W, pos, 0, y, z)
def en_cab(W, pos, x, y, z): e, R = E_['e'], E_['R']; return pos['Cabeza'] + W['Cabeza'] @ (R.h_(x, y, z) - e.P['Cabeza'])
def en_hoja(W, pos, u, x=0.0): e = E_['e']; return pos['Mandoble'] + W['Mandoble'] @ (e.ma['I']['a']*u + e.filo*x)     # un punto del mandoble: u a lo largo desde el mango, x hacia el filo
def palma_c(W, pos, l='I'): e = E_['e']; return pos['Mano' + l] + W['Mano' + l] @ e.agarre[l]

# ------------------------------------------------------------------------------ ayudas
def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
_FI = {}
def fijo(n, t, t0, x):
    """Dónde estaba x en el segundo t0: lo que deja el golpe se queda ahí aunque él siga."""
    if t <= t0 + .010 or n not in _FI: _FI[n] = np.asarray(x, float).copy()
    return _FI[n]
def nace(u, a=.18, b=.30): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))         # crece, se queda y se va

# ------------------------------------------------------------------------------ quieto
T_IDLE = 6.0
def p_idle(t):
    """El mandoble al hombro, la mano en la cintura y media sonrisa. Mira a los lados, le tiembla una oreja y se da dos golpecitos en la hombrera con la hoja."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .80, 2.62, 4.70, 4.90); k = tramo(t, 3.25, 4.10, .14, .20); go = abs(math.sin(TAU*(t - 3.25)*1.55))*k
    gi = curva([(0, 0), (.55, 0), (1.05, -21), (2.05, -23), (2.55, 15), (3.55, 18), (4.30, 3), (6.0, 0)], t); ml = curva([(0, 0), (.85, 0), (1.05, -7), (2.0, -4), (2.30, 9), (3.3, 5), (4.2, 0), (6.0, 0)], t); p = con()
    mas(p, cadera=(.010*s, .010*b - .004, 0), giro=(0, 1.0*s, -.7*s), torso=(-2.4*b + .8, gi*.16, .9*s), cabeza=(-1.2*b - 2*k, gi, 1.6*s2 - 2.5*k), respira=1.35*b - .25, mirada=(ml, 1.5*math.sin(TAU*t/T*2 + 1)), parpadoD=.86*par + .06*k, parpadoI=.86*par + .10*k, sonrie=(.25*k, .10*k), parpB=(.45*k, .35*k),
        manoI=(-.012*go, .046*go, .010*go, 0, .10*go, .12*go, *[0]*11), manoD=mm(.004*s, .006*b, 0), gola=.035*b, orejaD=(0, 0, 22*campana(t, 1.40, .15)), orejaI=(0, 0, 24*campana(t, 4.45, .14) + 16*campana(t, .52, .12)), cola=(2 + 3*b, 9*s + 5*math.sin(TAU*t/T*2 + .7), 26*campana(t, 2.9, .34) - 22*campana(t, 5.35, .30)), nariz=-2.5*campana(t, 2.25, .2))
    return p
T_GUA = 1.60
GUARDIA = dict(Q=(-.165, 1.120, .505), eje=(-.50, .82, .14), filo=(.30, .10, .95))
def GU(**k):
    """En guardia: las piernas abiertas, el lado izquierdo adelante y el mandoble a dos manos, inclinado hacia afuera para que no le tape la cara."""
    return con(**{**dict(cadera=(-.010, -.105, -.020), giro=(4, -24, 0), torso=(9, -8, 0), cabeza=(3, 2, -3), parpadoD=.27, parpadoI=.27, cenoD=11, cenoI=11, cejaD=0, sonrie=(0, 0), grune=(.18, .40), pieD=pie(.050, 0, .230, 0, 10), pieI=pie(-.085, 0, -.215, 7, -40), gola=.14, colaF=(0, 0, 0, .30), cola=(8, 0, 0), orejaD=(8, 4, 0), orejaI=(8, 4, 0)), **dos(**GUARDIA), **k})
def p_guardia(t):
    """Listo: rebota apenas en las rodillas, la punta del mandoble dibuja un ocho y la cola va de lado a lado."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(**{}); mas(p, cadera=(.012*w, -.024*b, .008*w), giro=(0, 1.8*w, 0), torso=(1.6*b, 0, .8*w), cabeza=(-1.4*b, -1.8*w, 1.0*w), respira=1.2*b, gola=.06*b, cola=(3*b, 14*w, 9*math.sin(a + .8)), parpadoD=.55*campana(t, 1.10, .08), parpadoI=.55*campana(t, 1.10, .08))
    for l in 'DI': mas(p, **{'mano' + l: mm(.008*w, .016*b, .008*w)})
    return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: los mismos reposos con las manos libres
T_LIB = 6.0
SUELTA = mano((-.560, .840, .110), (.18, .10, .98), (.10, -.98, .14), .35, 'T', polo=(1.0, -.2, -.7))
def _libre(p, **k):
    """La mano derecha cuelga relajada en vez de llevar el mandoble."""
    p['manoI'][:] = SUELTA; p['desliza'][0] = p['rueda'][0] = 0.0
    for a, v in k.items(): p[a][:] = v
    return p
def p_libre(t): p = p_idle(t); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); _libre(p); mas(p, manoI=mm(-.006*s, .008*b, .014*s)); return p
PU_D, PU_I = ((.300, 1.090, .500), (-.25, .55, -.80), (-.20, .80, .52)), ((-.330, 1.150, .330), (.30, .60, -.74), (.15, .78, .60))
def GL(**k):
    """En guardia sin arma: los puños arriba, como boxeador, con las garras listas."""
    return con(GU(), **{**dict(desliza=0, rueda=0, dosm=(0, -.115, 0, 0, 1), manoD=puño('D', *PU_D, polo=(1.0, -.9, -.2)), manoI=puño('I', *PU_I, polo=(1.0, -.9, -.2))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', 'desliza', 'rueda', 'dosm'): p[k] = q[k]
    mas(p, manoD=mm(.012*w, .020*b, .020*w), manoI=mm(.010*w, .024*(1 - b), -.020*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .88, .335                                                                                                # 1,0 bloque por segundo
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso: k = 0 atrás, 1 adelante."""
    c = mz(V(.520 + abre, .900, -.170), V(.300, 1.120, .470), k); a = mz(V(-.20, .55, .80), V(-.35, .62, -.70), k); d = mz(V(-.05, -.75, .66), V(-.30, .62, .72), k); return puño('D', c, a, d, 'T', polo=(.75, -.35, -1.0))
def p_caminar(t):
    """Paseo de rey: el pecho afuera, el mandoble al hombro y la cola que saluda a los lados."""
    T = T_CAM; u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); p = con(cadera=(0, -.040, 0), giro=(1, 0, 0), torso=(-1, 0, 0), cabeza=(-1, 0, 0), sonrie=(.35, .10), parpadoD=.16, parpadoI=.18)
    p['pieD'][:] = pie_ciclo(u, A_CAM, .115, .60, 24, 0, .030, 10, 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .115, .60, 24, 0, -.030, -10, 12); p['manoD'][:] = _brazo(.5 - .42*c)
    mas(p, cadera=(.038*st, .026*h, 0), giro=(0, -8*c, 4.2*st), torso=(1.2*h, 15*c, -6.5*st), cabeza=(-1.0*h, 0, 2.0*st), respira=.5*h, manoI=(0, .014*h, 0, 0, .03*h, .02*h, *[0]*11), gola=.03*h, cola=(12 + 5*h, 17*math.sin(a + 1.0), 12*math.sin(a + .2)), colaF=(.20, 0, 0, 0), viento=.5, orejaD=(2*h, 0, 0), orejaI=(2*h, 0, 0), parpadoD=.7*campana(t, .50, .07), parpadoI=.7*campana(t, .50, .07)); return p
def p_caminar_libre(t): p = p_caminar(t); _libre(p); k = .5 + .42*math.cos(TAU*t/T_CAM); p['manoI'][:] = espejo_(_brazo(k)); return p
def espejo_(m):
    m = np.array(m, float)
    for i in (0, 3, 6): m[i] = -m[i]
    return m
T_COR, A_COR = .56, .372
def p_correr(t, T=T_COR, A=A_COR, k=1.0):
    """Corre con todo: el cuerpo adelante, zancadas con vuelo, el mandoble saltando en el hombro, y la melena, la mantita y la cola que se quedan atrás."""
    u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(cadera=(0, -.070, -.010), giro=(12*k, 0, 0), torso=(8*k, 0, 0), cabeza=(2, 0, 0), parpadoD=.17, parpadoI=.20, cenoD=3, cenoI=4, sonrie=(.35, .10), boca=2.0)
    p['pieD'][:] = pie_ciclo(u, A, .30*k, .34, 38, 4, .020, 6, 30); p['pieI'][:] = pie_ciclo(u + .5, A, .30*k, .34, 38, 4, -.020, -6, 30); p['manoD'][:] = _brazo(.5 - .62*c, .03)
    mas(p, cadera=(.020*st, .052*h, 0), giro=(1.5*h, -12*c, 3.6*st), torso=(-3.0*h, 23*c, -5.0*st), cabeza=(1.2*h, 0, 1.4*st), respira=.5 + .4*h, manoI=(0, .022*h, .008*h, 0, .06*h, .05*h, *[0]*11), gola=.05 + .05*h, colaF=(0, 0, 0, .78), cola=(7 + 5*math.sin(2*a + 1.2), 6*math.sin(a + 1.0), 9*math.sin(a - .4)), viento=1.05*k, tela=(.30, 56), orejaD=(-10 + 4*h, 0, 0), orejaI=(-10 + 4*h, 0, 0), nariz=1.0*h); return p
def p_correr_libre(t): p = p_correr(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .62*math.cos(TAU*t/T_COR), .03)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .40
def AIRE(**k):
    """En el aire: las rodillas encogidas, el brazo libre arriba, los ojos bien abiertos y todo el pelo hacia arriba."""
    return con(**{**dict(cadera=(0, .030, 0), giro=(8, 0, 0), torso=(4, 0, 0), cabeza=(6, 0, 0), parpadoD=.02, parpadoI=.05, cejaD=.12, cejaI=.12, cenoD=-3, cenoI=-3, sonrie=(.7, .5), boca=11, pieD=pie(.040, .235, .175, 0, 12, 20, 0, 1), pieI=pie(-.040, .110, -.130, 0, -12, 46, 0, 1), manoD=palma('D', (.700, 1.480, .130), (.62, .72, .30), (.25, -.35, .90), .15, 'T'), manoI=AL_HOMBRO, gola=.12, colaF=(.45, 0, 0, .30), cola=(10, 0, 0), orejaD=(-8, 6, 0), orejaI=(-8, 6, 0)), **k})
def p_salto():
    """El juego ya lo está subiendo: se estira entero en un cuadro y enseguida encoge las piernas."""
    a = con(cadera=(0, -.155, -.020), giro=(16, 0, 0), torso=(12, 0, 0), cabeza=(-6, 0, 0), manoD=puño('D', (.560, .820, -.280), (-.2, .5, .8), (.1, -.8, .5), 'T'), parpadoD=.30, parpadoI=.30); b = con(cadera=(0, .060, .020), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.020, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -14, 56, 0, .6), manoD=palma('D', (.560, 1.660, .200), (.30, .95, .10), (0, -.2, 1), .3, 'T'), sonrie=(.7, .5), boca=9, parpadoD=.02, parpadoI=.04, colaF=(0, .30, 0, .3))
    return claves([(0, a), (.09, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    T = T_AIR; a = TAU*t/T; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoD=mm(.03*math.cos(a), .05*w, .04*math.sin(a + .7)), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 12*math.cos(a), 0)); p['viento'][0] = 0.0; return p
def p_aterriza():
    a = con(cadera=(0, -.255, -.050), giro=(20, 0, 0), torso=(18, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.080, 0, .080, 0, 22), pieI=pie(-.080, 0, -.080, 0, -22), manoD=palma('D', (.720, .940, .260), (.60, -.25, .75), (0, -1, .1), .1, 'R'), parpadoD=.55, parpadoI=.55, boca=5, sonrie=(.4, .2), colaF=(.3, 0, 0, 0), cola=(20, 0, 0)); b = con(P0(), cadera=(-.030, .015, 0), torso=(-5, 2, -3))
    return claves([(0, AIRE()), (.075, a), (.14, a), (.29, b), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .06, V(.22, .04, .16), 3, .55, .32, base=0, abre=.45), polvo(t, .06, V(-.22, .04, -.06), 3, .55, .32, base=3, abre=.45))
T_MON = 1.2
def MO(**k):
    """Montado: sentado arriba del lomo, que es más ancho que él, con las piernas en V colgando por los costados; una mano en la crin y el mandoble al hombro. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), manoD=puño('D', (.170, 1.000, .560), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), sonrie=(.5, .2), colaF=(0, 0, 0, .55), cola=(6, 0, 0)), **k})
def p_monta(t): T = T_MON*2; b = aire(t, T); s = seno(t, T); p = MO(); mas(p, torso=(-2*b, 0, 1.0*s), cabeza=(-1.0*b, 6*s, 1.2*s), respira=1.1*b, cola=(3*b, 9*s, 6*s), parpadoD=.8*parpadeo(t, 1.5), parpadoI=.8*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = MO(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), parpadoD=.18, parpadoI=.20, cenoD=3, cenoI=3, sonrie=(.8, .5), boca=6, viento=3.4); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, -.02*h, .03*h), manoI=(0, .02*h, 0, 0, .05*h, .05*h, *[0]*11), gola=.08 + .05*h, cola=(9*math.sin(a + 1), 4*h, 0)); return p


# ------------------------------------------------------------------------------ armarlo todo
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in ('maine_coon_pelea', 'maine_coon_gestos'):
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    import maine_coon_despeja as DES
    def T_(n, f, T):
        def g(t):
            e.tic = t; p = f(t)
            return p if DES.APAGADO else DES.aplica(p, DES.en(n, t), e)                                                  # lo que hay que correr la espada y las manos para que no se atraviesen
        g.sola = f; return g
    def corta(f, T, si):
        """Los efectos se apagan antes de que termine la animación: nada queda en el aire."""
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, G_, np.asarray(s, float)*k) for n, (x, G_, s) in d.items()}
        return g
    return [(n, T, T_(n, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L]
SIGUE = {'Cae': 'Caido_loop', 'Se_duerme': 'Dormido_loop', 'Se_sienta': 'Sentado_loop'}                                                             # clips que terminan en otra pose, y el bucle que los sigue
REPOSO = {'I': 'Idle_loop', 'G': 'Guardia_loop', 'L': 'Libre_loop', 'K': 'Guardia_libre_loop'}

_G = {}
def _hornea(nombres):
    """Hornea un grupo de clips en otro proceso; devuelve [(nombre, duración, cuadros, fps)]."""
    m, R = _G['m'], _G['R']; e = esqueleto(m, R); E_['e'] = e; ine = inercia(m, e, R); base = _G['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in nombres:
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); _FI.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, _G['escala'], sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if SIGUE.get(n) in _G['faltan']: n2 = SIGUE[n]; _, T2, f2, fx2, fps2, _ = T_[n2]; m.clips.clear(); q = hornear(m, e, ine, n2, T2, f2, fps2, fx2, _G['escala'], sigue=True, calienta=T2*2); out.append((n2, T2, q, fps2))
    return out

def animar(m, R, escala, solo=None, guarda=None):
    """solo: hornea nada más que esos clips (y los reposos, de donde salen todos). guarda: archivo donde dejar los reposos ya horneados, para probar más rápido."""
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m); todos = [(q[0], q[1]) for q in clips(e, R)]; BA = list(REPOSO.values()); falta = [(n, T) for n, T in todos if solo is None or n.replace('_loop', '') in solo or n in BA]; _G.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta}); R0 = None
    def reparte(L):
        g, w = [[], []], [0, 0]
        for n, T in sorted(L, key=lambda q: -q[1]): i = w.index(min(w)); g[i].append(n); w[i] += T + (1.2 if not n.endswith('_loop') else 3.4 + T)
        with multiprocessing.get_context('fork').Pool(2) as po: return {n: (T, z, fps) for L in po.map(_hornea, [q for q in g if q]) for n, T, z, fps in L}
    if guarda and os.path.exists(guarda): R0 = pickle.load(open(guarda, 'rb'))
    if R0 is None:
        R0 = reparte([(n, T) for n, T in falta if n in BA])
        if guarda: pickle.dump(R0, open(guarda, 'wb'))
    ine = inercia(m, e, R)
    for a, n in REPOSO.items(): _G['base'][a] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in R0[n][1][0].items() if k in ine.sueltas}
    m.clips.clear(); H = reparte([(n, T) for n, T in falta if n not in BA and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in _G['faltan'])]); H.update(R0)
    for n, T in falta: T, z, fps = H[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e

def posar(m, e, ine, nombre, p, dura=1.4, fx=None, t=0.0):
    """Una postura quieta con la tela y el pelo ya asentados."""
    ine.reinicia()
    for i in range(int(dura*120)): o, W, pos = ine.paso(p, 1/120)
    for v in o.values():
        if 't' in v: v['t'] = np.asarray(v['t'], float)*E_['R'].ESCALA
    m.clip(nombre, .1, lambda t, o=o: o, 30); return o, W, pos
def preparar(m, R): e = esqueleto(m, R); E_.update(e=e, R=R, m=m); return e, inercia(m, e, R)
