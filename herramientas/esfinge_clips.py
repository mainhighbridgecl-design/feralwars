"""Animaciones del Esfinge jugable, él y ella: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en esfinge_huesos.py;
los golpes y los hechizos, en esfinge_pelea.py; las emociones y las gracias, en esfinge_gestos.py.

Los nombres y los segundos son los de los Maine Coon, para que el juego los use igual. El bastón va en la misma mano que el mandoble.
Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (el bastón plantado al lado), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia sin arma, 'M' = montado.
Medidas en unidades del modelo (por ESCALA para el mundo). El corredor del juego va a 3 bloques por segundo.
"""
import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from esfinge_huesos import *
import bipedo
from esfinge_cuerpo import S, h_
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido

E_ = {}
ELLA = bool(S['ella'])
def el(a, b): return b if ELLA else a                            # el(lo de él, lo de ella)
KB = el(1.0, .93)                                                # los brazos de ella son más cortos
SUELTA_D = mano((.505, .845, .150), (-.18, .10, .98), (-.10, -.98, .16), .30, 'T', polo=(1.0, -.2, -.7))                     # la mano que cuelga relajada
SUELTA = tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(SUELTA_D))
PLANTADO = dict(Q=el((-.615, 0, .330), (-.560, 0, .330)), eje=el((-.090, 1, .015), (-.105, 1, .015)))
MANO_I0 = mano((-.62, .95, .30), (0, 1, 0), (0, 0, 1), 1.0, 'R', polo=(1.0, -.55, -.55))
BASE = dict(cadera=el((-.028, -.030, 0), (.038, -.030, 0)), giro=el((-1, 6, 2.2), (-1, -5, -3.4)), torso=el((-2, 2, -3.8), (-3, -2, 5.0)), cabeza=el((-2, 0, 1.6), (-2, 0, -2.6)), parpadoD=el(.08, .05), parpadoI=el(.10, .05), cejaD=.04, cejaI=.02, cenoD=-2, cenoI=-2, sonrie=(.35, .20), pieD=el(pie(.060, 0, .065, 0, 20), pie(.020, 0, .100, 0, 22)), pieI=el(pie(-.035, 0, -.040, 0, -20), pie(-.030, 0, -.035, 0, -18)), manoD=SUELTA_D, manoI=MANO_I0, **{k: v for k, v in PROPIO.items() if k != 'sonrie'})
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)
FR = V(0, 0, 1); TA = 1.045                                      # del puño a la contera

# ------------------------------------------------------------------------------ manos: el bastón se pide por donde tiene que quedar, y las manos lo buscan
HOM = {'D': V(.318, 1.300, 0), 'I': V(-.318, 1.300, 0)}
def _dedos(l, Q, eje, d):
    sg = 1 if l == 'D' else -1; f = np.array(d, float) if d is not None else Q - (HOM[l] + V(sg*.18, -.24, -.05)); f = f - eje*np.dot(f, eje); return uni(f) if np.linalg.norm(f) > .03 else marco(eje)[0]
def baston(Q, eje, frente=None, u2=None, ug=0.0, uq=0.0, d=None, d2=None, w='R', polo=(.95, -.60, -.45), polo2=(.95, -.60, -.45)):
    """El bastón con su punto uq en Q y el cubo hacia `eje`; `frente`, hacia dónde mira el ojo de los aros. La mano derecha lo agarra en ug y la izquierda (si u2) en u2.
    u va de -1,045 (la contera) a 1,08 (el cubo)."""
    e = E_['e']; Q, a = np.array(Q, float), uni(np.array(eje, float)); Q1 = Q + a*(ug - uq); d1 = _dedos('I', Q1, a, d); RM = M_(a, cruz(d1, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q1 - RM @ e.agarre['I'], a, d1, 1.0, w, polo), desliza=-ug, rueda=0.0)
    f = np.array((0, 0, 1) if frente is None else frente, float); f = f - a*np.dot(f, a)
    if np.linalg.norm(f) > .05: f = uni(f); an = math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f))); r['rueda'] = an - 180*round(an/180)          # los aros se ven igual de los dos lados
    r['dosm'] = (0, .15, 0, 0, 1)
    if u2 is not None: Q2 = Q + a*(u2 - uq); dd = _dedos('D', Q2, a, d2); RM = M_(a, cruz(dd, a)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], a, dd, 1.0, w, polo2); r['dosm'] = (1, u2, *dd)
    return r
def plantado(x=0.0, z=0.0, y=0.0, **k): Q = V(*PLANTADO['Q']) + V(x, y, z); return baston(Q, PLANTADO['eje'], (0, 0, 1), ug=k.pop('ug', el(-.075, -.115)), uq=-TA, d=k.pop('d', (.45, .05, .90)), polo=k.pop('polo', (1.0, -.70, -.45)), **k)
def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); a = cruz(d, n) if l == 'I' else cruz(n, d); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)
def puño(l, c, a, d, w='R', polo=(1.0, -.5, -.3)):
    e = E_['e']; a = uni(np.array(a, float)); d = np.array(d, float); d = uni(d - a*np.dot(d, a)); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, 1.0, w, polo)
def espejo_(m):
    m = np.array(m, float)
    for i in (0, 3, 6): m[i] = -m[i]
    return m
def en_cab(W, pos, x, y, z): e = E_['e']; return pos['Cabeza'] + W['Cabeza'] @ (h_(x, y, z) - e.P['Cabeza'])
def en_baston(W, pos, u, x=0.0): e = E_['e']; return pos['Baston'] + W['Baston'] @ (e.ma['I']['a']*u + e.frente*x)
def foco(W, pos): return pos['Cubo'].copy()
def palma_c(W, pos, l='D', y=0.0, z=0.0):
    """El centro de la palma; y: cuánto se despega de ella, z: hacia los dedos."""
    e = E_['e']; q = e.ma[l]; return pos['Mano' + l] + W['Mano' + l] @ (e.agarre[l] + q['n']*y + q['d']*z)
def palma_n(W, l='D'): e = E_['e']; return W['Mano' + l] @ e.ma[l]['n']

# ------------------------------------------------------------------------------ ayudas
def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
_FI = {}
def fijo(n, t, t0, x):
    if t <= t0 + .010 or n not in _FI: _FI[n] = np.asarray(x, float).copy()
    return _FI[n]
def nace(u, a=.18, b=.30): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))

# ------------------------------------------------------------------------------ quieto
T_IDLE = 6.0
def p_idle(t):
    """El bastón plantado, una mano en él y la otra suelta. Respira, sigue con las orejas lo que oye antes de mirar, y a mitad de camino el cubo se le escapa de los aros: lo mira de reojo y vuelve a su lugar."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .80, 2.55, 4.90, 5.08); k = tramo(t, 3.10, 4.35, .25, .30); p = con()
    gi = curva([(0, 0), (.60, 0), (1.10, 19), (2.00, 21), (2.55, 2), (3.05, -4), (3.35, -21), (4.20, -20), (4.75, 0), (6.0, 0)], t); ml = curva([(0, 0), (.90, 0), (1.08, 7), (2.0, 4), (2.6, 0), (3.10, -7), (4.10, -6), (4.4, 0), (6.0, 0)], t)
    mas(p, cadera=(.008*s, .010*b - .004, 0), giro=(0, .8*s, -.6*s), torso=(-2.2*b + .7, gi*.14, .8*s), cabeza=(-1.2*b - 6*k, gi, 1.5*s2 - 2.0*k), respira=1.45*b - .25, mirada=(ml, 1.2*math.sin(TAU*t/T*2 + 1) + 5*k), parpadoD=.88*par, parpadoI=.88*par, cejaD=.10*k, cejaI=.10*k, sonrie=(.35*k, .30*k), manoD=mm(.004*s, .008*b, .010*s2),
        orejaD=(0, 0, 26*campana(t, .72, .22) + 14*campana(t, 5.2, .15)), orejaI=(0, 0, 26*campana(t, 2.95, .24) + 12*campana(t, 5.3, .15)), cola=(2 + 3*b, 8*s + 4*math.sin(TAU*t/T*2 + .7), 24*campana(t, 2.2, .34) - 20*campana(t, 5.35, .30)), nariz=-2.5*campana(t, 1.75, .2), cubo=(.17*k*(1 + .12*math.sin(TAU*t*1.4)), .16*k), gira=ps(t, 3.15, 4.40), llama=.25*k)
    return p
T_GUA = 1.60
GUARDIA = dict(Q=(-.545*KB, 1.040, .430), eje=(-.13, .945, .30))
ABIERTA = lambda y=0.0, z=0.0, x=0.0, ci=.30: palma('D', (.385*KB + x, 1.070 + y, .640*KB + z), (-.06, .74, .66), (-.08, -.62, .78), ci, 'R', polo=(1.0, -.75, -.35), pulgar=.05)          # la mano abierta hacia el otro, con las garras afuera
def GU(**k):
    """En guardia: las piernas abiertas, el bastón en alto a la derecha y la izquierda abierta adelante, lista para soltar magia."""
    return con(**{**dict(cadera=(-.010, -.100, -.020), giro=(4, -22, 0), torso=(7, -4, 0), cabeza=(4, 2, el(-2, 3)), parpadoD=.26, parpadoI=.26, cenoD=el(10, 7), cenoI=el(10, 7), cejaD=0, cejaI=0, sonrie=(0, 0), grune=(.15, .15), pieD=pie(.050, 0, .215, 0, 8), pieI=pie(-.080, 0, -.200, 7, -40), manoD=ABIERTA(), colaF=(.25, 0, 0, .15), cola=(8, 0, 0), orejaD=(10, 5, 0), orejaI=(10, 5, 0), llama=1.25, **baston(**GUARDIA, d=(.42, .1, .90), polo=(1.0, -.70, -.40))), **k})
def p_guardia(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.010*w, -.022*b, .008*w), giro=(0, 1.6*w, 0), torso=(1.4*b, 0, .7*w), cabeza=(-1.2*b, -1.6*w, .9*w), respira=1.2*b, cola=(3*b, 13*w, 10*math.sin(a + .8)), parpadoD=.55*campana(t, 1.10, .08), parpadoI=.55*campana(t, 1.10, .08), manoI=mm(.006*w, .014*b, .006*w), manoD=(.010*math.sin(a + .5), .018*b, .014*w, *[0]*6, .10*b, *[0]*7), llama=.20*b); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma
T_LIB = 6.0
def _libre(p, **k):
    p['manoI'][:] = SUELTA; p['desliza'][0] = p['rueda'][0] = 0.0; p['dosm'][0] = 0
    for a, v in k.items(): p[a][:] = v
    return p
def p_libre(t): p = p_idle(t); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); _libre(p); mas(p, manoI=mm(-.006*s, .008*b, .012*s)); p['cubo'][:] = (0, 1); return p
def GL(**k):
    """En guardia sin arma: las dos manos abiertas, con las garras listas."""
    return con(GU(), **{**dict(desliza=0, rueda=0, dosm=(0, .15, 0, 0, 1), manoD=ABIERTA(), manoI=palma('I', (-.330*KB, 1.010, .520*KB), (.12, .55, .82), (.10, -.75, .60), .35, 'R', polo=(1.0, -.70, -.35), pulgar=.05)), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoI', 'desliza', 'rueda', 'dosm'): p[k] = q[k]
    mas(p, manoI=(.010*w, .022*(1 - b), -.016*w, *[0]*6, .10*(1 - b), *[0]*7)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM, AP_CAM = .88, .335, .60                                                                                   # 1,0 bloque por segundo
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso: k = 0 atrás, 1 adelante. Suelto, con la manga colgando."""
    c = mz(V(.505*KB + abre, .880, -.150), V(.410*KB + abre, .990, .410), k); a = mz(V(-.20, .35, .92), V(-.35, .55, .40), k); d = mz(V(-.02, -.90, .42), V(-.22, .10, .96), k); return palma('D', c, d, mz(V(-1, 0, .1), V(-.85, -.50, 0), k), .35, 'T', polo=(.85, -.35, -1.0), pulgar=.3)
def _apoyo(u):
    """La contera en el ciclo: apoya cuando apoya la pierna izquierda y va hacia atrás con el suelo; en el aire vuelve adelante."""
    u %= 1.0; ap = .56
    if u < ap: k = u/ap; return A_CAM*ap/AP_CAM*(1 - 2*k), 0.0
    k = (u - ap)/(1 - ap); A = A_CAM*ap/AP_CAM; return -A + 2*A*(k - .10*math.sin(TAU*k)), .085*math.sin(math.pi*k)**1.1
def p_caminar(t):
    """Camina con el bastón: lo planta a cada paso de la izquierda. La espalda derecha, la cola tranquila."""
    T = T_CAM; u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); z, y = _apoyo(u); k = el(1.0, 1.55); x0 = PLANTADO['Q'][0]; top = V(x0 - .085, 1.0, .330 + .30*z)
    ft = V(x0 - .010, y, .330 + z); p = con(cadera=(0, -.040, 0), giro=(1, 0, 0), torso=(-1, 0, 0), cabeza=(-1, 0, 0), sonrie=(.30, .15), parpadoD=.12, parpadoI=.12, **baston(ft, top - V(x0 - .010, 0, .330 + z), (0, 0, 1), ug=el(-.055, -.10), uq=-TA, d=(.45, .05, .90), polo=(1.0, -.70, -.45)))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .110, AP_CAM, 24, 0, el(.020, -.030), el(9, 5), 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .110, AP_CAM, 24, 0, el(-.020, .030), el(-9, -5), 12); p['manoD'][:] = _brazo(.5 - .40*c)
    mas(p, cadera=(.034*st*k, .024*h, 0), giro=(0, -7*c, 4.0*st*k), torso=(1.1*h, 12*c, -5.6*st*k), cabeza=(-1.0*h, 0, 1.6*st*k), respira=.5*h, cola=(10 + 4*h, 15*math.sin(a + 1.0), 12*math.sin(a + .2)), colaF=(.25, 0, 0, 0), viento=.5, orejaD=(3*h, 0, 0), orejaI=(3*h, 0, 0), parpadoD=.75*campana(t, .50, .07), parpadoI=.75*campana(t, .50, .07)); return p
def p_caminar_libre(t): p = p_caminar(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .40*math.cos(TAU*t/T_CAM))); return p
T_COR, A_COR = .56, .372
CORRE = dict(Q=(-.600*KB, 1.000, .270), eje=(-.175, .80, .575))
def p_correr(t, T=T_COR, A=A_COR, k=1.0):
    """Corre inclinado, con el bastón al costado apuntando adelante y la capa, las mangas y la cola que se quedan atrás."""
    u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); z = .5 + .5*c; q = V(*CORRE['Q']) + V(-.015*c, .022*h, .070*c); p = con(cadera=(0, -.070, -.010), giro=(12*k, 0, 0), torso=(8*k, 0, 0), cabeza=(2, 0, 0), parpadoD=.17, parpadoI=.17, cenoD=3, cenoI=3, sonrie=(.25, .10), boca=1.5, **baston(q, V(*CORRE['eje']) + V(0, .05*c, 0), (0, 0, 1), d=(.40, -.10, .90), polo=(1.0, -.55, -.60)))
    p['pieD'][:] = pie_ciclo(u, A, .30*k, .34, 38, 4, .015, 6, 30); p['pieI'][:] = pie_ciclo(u + .5, A, .30*k, .34, 38, 4, -.015, -6, 30); p['manoD'][:] = _brazo(.5 - .62*c, .03)
    mas(p, cadera=(.018*st, .050*h, 0), giro=(1.5*h, -11*c, 3.4*st), torso=(-2.8*h, 19*c, -4.6*st), cabeza=(1.2*h, 0, 1.3*st), respira=.5 + .4*h, colaF=(0, 0, 0, .80), cola=(8 + 5*math.sin(2*a + 1.2), 6*math.sin(a + 1.0), 9*math.sin(a - .4)), viento=.85*k, tela=(.28, 50), orejaD=(-14 + 4*h, 4, 0), orejaI=(-14 + 4*h, 4, 0), nariz=1.0*h); return p
def p_correr_libre(t): p = p_correr(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .62*math.cos(TAU*t/T_COR), .03)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .40
EN_AIRE = dict(Q=(-.640*KB, 1.130, .250), eje=(-.20, .95, .22))
def AIRE(**k): return con(**{**dict(cadera=(0, .030, 0), giro=(8, 0, 0), torso=(4, 0, 0), cabeza=(6, 0, 0), parpadoD=.0, parpadoI=.0, cejaD=.12, cejaI=.12, cenoD=-3, cenoI=-3, sonrie=(.5, .4), boca=9, pieD=pie(.040, .235, .175, 0, 12, 20, 0, 1), pieI=pie(-.040, .110, -.130, 0, -12, 46, 0, 1), manoD=palma('D', (.700*KB, 1.400, .170), (.70, .60, .35), (.10, -.80, .55), .10, 'T'), colaF=(.35, 0, 0, .40), cola=(10, 0, 0), orejaD=(-8, 6, 0), orejaI=(-8, 6, 0), **baston(**EN_AIRE, d=(.35, 0, .95), w='T', polo=(1.0, -.5, -.5))), **k})
def p_salto():
    a = con(cadera=(0, -.155, -.020), giro=(16, 0, 0), torso=(12, 0, 0), cabeza=(-6, 0, 0), manoD=palma('D', (.560*KB, .820, -.220), (.1, -.8, -.5), (-1, 0, 0), .3, 'T'), parpadoD=.30, parpadoI=.30, **baston((-.62*KB, 1.02, .28), (-.14, .96, .20), d=(.35, 0, .95), w='T')); b = con(cadera=(0, .060, .020), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.020, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -14, 56, 0, .6), manoD=palma('D', (.600*KB, 1.560, .200), (.35, .90, .20), (-.2, -.3, 1), .15, 'T'), sonrie=(.6, .5), boca=7, parpadoD=.0, parpadoI=.0, colaF=(0, .30, 0, .3), **baston((-.62*KB, 1.22, .28), (-.18, .97, .14), d=(.35, 0, .95), w='T'))
    return claves([(0, a), (.09, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    T = T_AIR; a = TAU*t/T; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoD=mm(.03*math.cos(a), .05*w, .04*math.sin(a + .7)), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 12*math.cos(a), 0)); return p
def p_aterriza():
    a = con(cadera=(0, -.245, -.050), giro=(20, 0, 0), torso=(16, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.080, 0, .080, 0, 22), pieI=pie(-.080, 0, -.080, 0, -22), manoD=palma('D', (.700*KB, .900, .300), (.60, -.25, .75), (0, -1, .1), .1, 'R'), parpadoD=.55, parpadoI=.55, boca=4, sonrie=(.4, .3), colaF=(.3, 0, 0, 0), cola=(20, 0, 0), **plantado(-.020, .040, .02, ug=-.16)); b = con(P0(), cadera=(-.020, .012, 0), torso=(-5, 2, -3))
    return claves([(0, AIRE()), (.075, a), (.14, a), (.29, b), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .06, V(.22, .04, .16), 3, .55, .32, base=0, abre=.45), polvo(t, .06, V(-.22, .04, -.06), 3, .55, .32, base=3, abre=.45))
T_MON = 1.2
def MO(**k):
    """Montado: sentado arriba del lomo, las piernas en V por los costados, una mano en la crin y el bastón en alto. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), manoD=puño('D', (.170, .950, .520), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), sonrie=(.4, .2), colaF=(0, 0, 0, .60), cola=(10, 0, 0), **baston((-.640*KB, 1.000, .330), (-.16, .96, .20), d=(.35, 0, .95), w='T', ug=-.72, uq=-.72, polo=(1.0, -.6, -.4))), **k})
def p_monta(t): T = T_MON*2; b = aire(t, T); s = seno(t, T); p = MO(); mas(p, torso=(-2*b, 0, 1.0*s), cabeza=(-1.0*b, 6*s, 1.2*s), respira=1.1*b, cola=(3*b, 9*s, 6*s), parpadoD=.8*parpadeo(t, 1.5), parpadoI=.8*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = MO(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), parpadoD=.18, parpadoI=.18, cenoD=3, cenoI=3, sonrie=(.6, .4), boca=4, viento=3.4, tela=(.30, 64)); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, -.02*h, .03*h), manoI=mm(-.05, .11 + .02*h, -.02), cola=(9*math.sin(a + 1), 4*h, 0), orejaD=(-12 + 3*h, 0, 0), orejaI=(-12 + 3*h, 0, 0)); return p


# ------------------------------------------------------------------------------ armarlo todo
def agarra(p, e, w):
    """La mano izquierda sigue al bastón según dónde quedó la derecha."""
    q, o = p['manoI'], p['manoD']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; Q = q[:3] + RM @ e.agarre['I'] + a*(float(p['dosm'][1]) + float(p['desliza'][0])); dd = p['dosm'][2:5]; dd = dd - a*np.dot(dd, a); dd = uni(dd) if np.linalg.norm(dd) > .03 else marco(a)[0]; RD = M_(a, cruz(dd, a)); c = Q - RD @ e.ma['D']['M'].T @ e.agarre['D']
    R0 = M_(uni(o[3:6]), cruz(uni(o[6:9]), uni(o[3:6]))); R = mezcla_giro(R0, RD, w); o[:3] = o[:3]*(1 - w) + c*w; o[3:6], o[6:9] = R[:, 0], R[:, 2]; o[9] = o[9]*(1 - w) + w; o[10:13] = o[10:13]*(1 - w) + q[10:13]*w
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in ('esfinge_pelea', 'esfinge_gestos'):
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    def T_(n, f, T):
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
    return [(n, T, T_(n, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L]
SIGUE = {'Cae': 'Caido_loop', 'Se_duerme': 'Dormido_loop', 'Se_sienta': 'Sentado_loop'}
REPOSO = {'I': 'Idle_loop', 'G': 'Guardia_loop', 'L': 'Libre_loop', 'K': 'Guardia_libre_loop'}

def _mezcla_hueso(a, b, k, e0):
    r = {}
    if 'r' in a or 'r' in b: r['r'] = mezcla_giro(np.asarray(a.get('r', I3), float), np.asarray(b.get('r', I3), float), k)
    if a.get('t') is not None or b.get('t') is not None: r['t'] = np.asarray(a.get('t', (0, 0, 0)), float)*(1 - k) + np.asarray(b.get('t', (0, 0, 0)), float)*k
    if 's' in a or 's' in b: r['s'] = np.asarray(a.get('s', e0), float)*(1 - k) + np.asarray(b.get('s', e0), float)*k
    return r
EMPALMES = (('Se_para', 'Sentado_loop', None), ('Se_duerme', 'Sentado_loop', None), ('Despierta', 'Dormido_loop', 'Sentado_loop'), ('Levanta', 'Caido_loop', None))
def empalma(z, piezas, efectos, dura=.32):
    """Lo que cuelga llega distinto a cada clip: en el primer tercio de segundo sale de como lo dejó el bucle de antes, y en el último va a como lo espera el de después. z: {clip: (T, [poses])}."""
    for n, de, a in EMPALMES:
        if n not in z: continue
        T, P = z[n]; k = len(P) - 1
        for i in range(k + 1):
            t = T*i/k
            for b, w in ((de, suave(t/dura)), (a, suave((T - t)/dura))):
                if b is None or w >= 1 or b not in z: continue
                Q = z[b][1][0]; P[i] = {h: (_mezcla_hueso(Q.get(h, {}), P[i].get(h, {}), w, piezas[h]['escala']) if h not in efectos else P[i].get(h, {})) for h in P[i].keys() | (Q.keys() - efectos)}
    return z
_G = {}
def _hornea(nombres):
    m, R = _G['m'], _G['R']; e = esqueleto(m, R); E_['e'] = e; ine = inercia(m, e, R); base = _G['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in nombres:
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); _FI.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, _G['escala'], sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if SIGUE.get(n) in _G['faltan']: n2 = SIGUE[n]; _, T2, f2, fx2, fps2, _ = T_[n2]; m.clips.clear(); q = hornear(m, e, ine, n2, T2, f2, fps2, fx2, _G['escala'], sigue=True, calienta=T2*2); out.append((n2, T2, q, fps2))
    return out
PROCESOS = 2
def animar(m, R, escala, solo=None, guarda=None):
    """solo: hornea nada más que esos clips (y los reposos, de donde salen todos). guarda: archivo donde dejar los reposos ya horneados."""
    if abs(m.escala - 1) > 1e-6: raise ValueError('hay que animar con el modelo en sus medidas de modelar, antes de achica()')
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m); todos = [(q[0], q[1]) for q in clips(e, R)]; BA = list(REPOSO.values()); falta = [(n, T) for n, T in todos if solo is None or n.replace('_loop', '') in solo or n in BA]; _G.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta}); R0 = None
    def reparte(L):
        g, w = [[] for _ in range(PROCESOS)], [0]*PROCESOS
        for n, T in sorted(L, key=lambda q: -q[1]): i = w.index(min(w)); g[i].append(n); w[i] += T + (1.2 if not n.endswith('_loop') else 3.4 + T)
        with multiprocessing.get_context('fork').Pool(PROCESOS) as po: return {n: (T, z, fps) for L in po.map(_hornea, [q for q in g if q], chunksize=1) for n, T, z, fps in L}
    if guarda and os.path.exists(guarda): R0 = pickle.load(open(guarda, 'rb'))
    if R0 is None:
        R0 = reparte([(n, T) for n, T in falta if n in BA])
        if guarda: pickle.dump(R0, open(guarda, 'wb'))
    ine = inercia(m, e, R)
    for a, n in REPOSO.items(): _G['base'][a] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in R0[n][1][0].items() if k in ine.sueltas}
    m.clips.clear(); H = reparte([(n, T) for n, T in falta if n not in BA and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in _G['faltan'])]); H.update(R0)
    empalma({n: (H[n][0], H[n][1]) for n in H}, m.piezas, set(R.efectos_de(m)))
    for n, T in falta: T, z, fps = H[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e
def preparar(m, R): e = esqueleto(m, R); E_.update(e=e, R=R, m=m); return e, inercia(m, e, R)
