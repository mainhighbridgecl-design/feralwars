"""Animaciones del Angora jugable: las de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en angora_huesos.py; los golpes y lo que le pasa, en
angora_pelea.py; las emociones, en angora_gestos.py; las habilidades, en angora_clerigo.py, angora_mago.py y angora_arquero.py.

Estos archivos se leen tres veces, una por clase: de(c, m, a) da lo del clérigo, lo del mago o lo del arquero, y CL dice con cuál se está leyendo (ver lee()). Cada lista de clips dice de
quién es cada uno: 'todos' (emociones, gracias y lo que se hace sin arma: van en modelo.glb y las usa cualquier clase) o de una clase. Los del mago terminan en _m y los del arquero en _a.
Los segundos son los de los demás gatos, para que el juego los use igual. El arma va siempre en la mano I: el cayado, el bastón y también el arco (tira la D).
Cada clip sale de un reposo y vuelve a uno: 'I' = Idle, 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia sin arma. Medidas en unidades del modelo (por ESCALA para el mundo).
"""
import importlib, math, multiprocessing, os, pickle, random, sys
import numpy as np
from prismas import *
from bipedo import *
from angora_huesos import *
import bipedo
import angora_vivo as G
from angora import h_, KM
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido

CL = QUE[0]; ARCO = CL == 'arquero'; SU = {'clerigo': '', 'mago': '_m', 'arquero': '_a'}[CL]
def de(c, m, a): return {'clerigo': c, 'mago': m, 'arquero': a}[CL]
def suyo(n): return n[:-5] + SU + '_loop' if n.endswith('_loop') else n + SU
KB = 1.0                                                         # cuánto miden los brazos respecto de los de él
SUELTA_D = mano((.448, .838, .150), (-.62, .22, .75), (.26, -.92, .30), .24, 'T', polo=(1.0, -.4, -.6))                       # la mano que cuelga relajada
SUELTA = tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(SUELTA_D))
CADERA_D = mano((.350, .945, .030), (-.05, .62, .78), (-.80, -.52, .30), .92, 'T', polo=(1.0, .10, -.75))                       # el puño en la cadera, con el codo bien afuera
CADERA_I = tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(CADERA_D))
SOLAPA_D = mano((.215, 1.150, .335), (.10, .92, .36), (-.95, .16, .10), .88, 'T', polo=(1.0, -.30, -.35))                       # tomado de la estola, como quien va a dar un sermón
MAGIA_D = mano((.540, 1.030, .215), (.52, .10, -.84), (.80, .16, .56), .16, 'T', polo=(1.0, -.75, -.45), pulgar=.05)              # la palma hacia arriba, a un costado: siempre a punto de encender algo
PALMA_D = mano((.485, 1.020, .330), (.80, .05, .50), (.20, .12, 1), .10, 'T', polo=(1.0, -.8, -.3))                            # con la palma hacia arriba, por si baja una pluma
PLANTADO = de(dict(Q=(-.630, 0, .250), eje=(-.050, 1, .015), fr=(.90, 0, .45)), dict(Q=(-.640, 0, .235), eje=(-.045, 1, .010), fr=(.94, 0, .34)), dict(Q=(-.625, .965, .245), eje=(-.06, 1, .03), fr=(-1, 0, .34)))
TA = de(.965, .945, 0.0)                                         # del puño a la contera
MANO_I0 = mano((-.62, .95, .30), (0, 1, 0), (0, 0, 1), 1.0, 'R', polo=(1.0, -.7, -.3))
OREJAS = de(dict(orejaD=(0, 2, 4), orejaI=(4, 25, -18)), dict(orejaD=(2, 20, 12), orejaI=(4, 33, -18)), dict(orejaD=(0, 2, 4), orejaI=(4, 22, -14)))          # la derecha no oye: la lleva caída. Las del mago salen por el ala del sombrero
BASE = {**de(dict(cadera=(.010, -.014, 0), giro=(0, 3, 1.0), torso=(-1, -3, -1), cabeza=(-2, 3, 5), pieD=pie(.020, 0, .055, 0, 16), pieI=pie(-.010, 0, -.030, 0, -20)),
             dict(cadera=(-.010, -.014, 0), giro=(0, -3, -1.0), torso=(-1, 3, 1), cabeza=(-3, -3, -5), pieD=pie(.020, 0, .060, 0, 20), pieI=pie(-.010, 0, -.030, 0, -18)),
             dict(cadera=(.012, -.014, 0), giro=(0, 4, 1.2), torso=(-1, -2, -1), cabeza=(-3, 5, 4), pieD=pie(.020, 0, .060, 0, 18), pieI=pie(-.012, 0, -.030, 0, -20))),
        **dict(parpadoD=.20, parpadoI=.20, cenoD=-13, cenoI=-13, cejaD=0, cejaI=0, respira=.4, manoD=de(SOLAPA_D, MAGIA_D, CADERA_D), manoI=MANO_I0), **OREJAS, **PROPIO}
_con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
_PL = {}
def con(b=None, **k):
    """Una postura: la de reposo, con el arma parada a su derecha, y lo que se diga."""
    if b is None and 'manoI' not in k:
        if _PL.get('e') is not E_['e']: _PL.update(e=E_['e'], p=plantado())
        k = {**_PL['p'], **k}
    return _con(b, **k)
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)
FR = V(0, 0, 1)
def mezcla_mano(a, b, k): a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - k) + b*k

# ------------------------------------------------------------------------------ manos: el arma se pide por donde tiene que quedar, y las manos la buscan
HOM = {'D': V(.262, 1.328, 0), 'I': V(-.262, 1.328, 0)}
def _dedos(l, Q, eje, d):
    sg = 1 if l == 'D' else -1; f = np.array(d, float) if d is not None else Q - (HOM[l] + V(sg*.18, -.24, -.05)); f = f - eje*np.dot(f, eje); return uni(f) if np.linalg.norm(f) > .03 else marco(eje)[0]
def arma(Q, eje, frente=None, u2=None, ug=0.0, uq=0.0, d=None, d2=None, w='R', polo=(1.0, -.65, -.40), polo2=(.95, -.60, -.45)):
    """El arma con su punto uq en Q y la punta hacia `eje`; `frente`, hacia dónde abre el gancho o hacia dónde tira el arco. La mano I la agarra en ug y la D (si u2) en u2.
    u va de -TA (la contera) a cerca de 1,1 (la estrella)."""
    e = E_['e']; Q, a = np.array(Q, float), uni(np.array(eje, float)); Q1 = Q + a*(ug - uq); d1 = _dedos('I', Q1, a, d); RM = M_(a, cruz(d1, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q1 - RM @ e.agarre['I'], a, d1, 1.0, w, polo), desliza=-ug, rueda=0.0, espL=(0, 0, 0, 0, 0, 1, 0, 0, 0, 1))
    f = np.array(PLANTADO['fr'] if frente is None else frente, float); f = f - a*np.dot(f, a)
    if np.linalg.norm(f) > .05: f = uni(f); r['rueda'] = math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f)))
    r['dosm'] = (0, .15, 0, 0, 1)
    if u2 is not None: Q2 = Q + a*(u2 - uq); dd = _dedos('D', Q2, a, d2); RM = M_(a, cruz(dd, a)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], a, dd, 1.0, w, polo2); r['dosm'] = (1, u2, *dd)
    return r
def plantado(x=0.0, z=0.0, y=0.0, **k):
    """En reposo: el bastón parado en el suelo a su derecha, o el arco al costado."""
    Q = V(*PLANTADO['Q']) + V(x, y, z); return arma(Q, k.pop('eje', PLANTADO['eje']), k.pop('fr', PLANTADO['fr']), ug=k.pop('ug', .020 if not ARCO else 0.0), uq=-TA, d=k.pop('d', (.45, 0, 1)), polo=k.pop('polo', de((1.0, -.7, -.2), (1.0, -.7, -.2), (1.0, -.6, -.4))), **k)
def _RM(fr, alto): K = E_['e'].arco; a = uni(np.array(alto, float)); f = np.array(fr, float); f = uni(f - a*np.dot(f, a)); return M_(a, f) @ M_(K.a, K.f).T, a, f
def nudo(Q, fr, alto, t=0.0):
    """Dónde queda la muesca de la flecha, en el mundo, con la cuerda estirada t."""
    K = E_['e'].arco; RM, a, f = _RM(fr, alto); return np.array(Q, float) + RM @ (K.N0 - K.f*t*K.k)
def mano_cuerda(N, f, a, gira=0.0, w='R', polo=(1.0, .25, -.6), ci=.82, baja=0.0):
    """La D con los dedos en la cuerda: el dorso afuera, el pulgar arriba. gira: cuánto rueda la muñeca."""
    e = E_['e']; d = uni(f*.92 + V(-.30, baja, 0)); th = uni(a - d*np.dot(a, d)); th = eje_giro(d, math.radians(-gira)) @ th; RM = M_(th, cruz(d, th)) @ e.ma['D']['M'].T; return mano(np.asarray(N, float) - RM @ e.pellizco, th, d, ci, w, polo, .55)
def tiro(Q, fr=(0, 0, 1), alto=(0, 1, 0), t=0.0, toma=False, w='R', polo=(.95, -.60, -.35), poloD=(1.0, .25, -.6), gira=0.0, ci=.82, baja=0.0, d=None):
    """El arco con la empuñadura en Q, tirando hacia fr y con la pala de arriba hacia alto. t: cuánto está estirado; toma: la D tiene la cuerda."""
    RM, a, f = _RM(fr, alto); r = {**arma(Q, alto, fr, d=f if d is None else d, w=w, polo=polo), 'tensa': t, 'dosm': (float(toma), 0, 0, 0, 1)}
    if toma: r['manoD'] = mano_cuerda(nudo(Q, fr, alto, t), f, a, gira, w, poloD, ci, baja); r['fle'] = (1, 1, 0)
    return r
def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); th = cruz(n, d) if l == 'D' else cruz(d, n); q = e.ma[l]; RM = np.column_stack([d, n, cruz(d, n)]) @ np.column_stack([q['d'], q['n'], cruz(q['d'], q['n'])]).T; a = RM @ q['a']; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)
def puño(l, c, a, d, w='R', polo=(1.0, -.5, -.3), ci=1.0):
    """El puño con el pulgar hacia a y los nudillos hacia d."""
    e = E_['e']; a = uni(np.array(a, float)); d = np.array(d, float); d = uni(d - a*np.dot(d, a)); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, ci, w, polo)
def espejo_(m):
    m = np.array(m, float)
    for i in (0, 3, 6): m[i] = -m[i]
    return m
def en_cab(W, pos, x, y, z): e = E_['e']; return pos['Cabeza'] + W['Cabeza'] @ (h_(x, y, z) - e.P['Cabeza'])
def en_arma(W, pos, u, x=0.0): e = E_['e']; return pos['Mandoble'] + W['Mandoble'] @ (e.ma['I']['a']*u + e.frente*x)
def foco(W, pos):
    """De dónde sale su magia: la estrella del cayado o la chispa del bastón."""
    return pos['Lucero'] + W['Lucero'] @ V(0, -.12, 0) if CL == 'clerigo' else pos['Chispazo'].copy() if CL == 'mago' else pos['Flecha'].copy()
def palma_c(W, pos, l='D', y=0.0, z=0.0):
    """El centro de la palma; y: cuánto se despega de ella, z: hacia los dedos."""
    e = E_['e']; q = e.ma[l]; return pos['Mano' + l] + W['Mano' + l] @ (e.agarre[l] + q['n']*y + q['d']*z)
def palma_n(W, l='D'): e = E_['e']; return W['Mano' + l] @ e.ma[l]['n']
def punta_flecha(W, pos): e = E_['e']; return pos['Flecha'] + W['Flecha'] @ (e.arco.d0*.98)

# ------------------------------------------------------------------------------ ayudas
def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
_FI = {}
def fijo(n, t, t0, x):
    """Dónde estaba algo en el segundo t0: lo que se suelta ahí, ahí se queda."""
    if t <= t0 + .010 or n not in _FI: _FI[n] = np.asarray(x, float).copy()
    return _FI[n]
def nace(u, a=.18, b=.30): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))

# ------------------------------------------------------------------------------ quieto
T_IDLE = 6.0
def p_idle(t, **k0):
    """Respira, mueve la oreja buena hacia lo que oye antes de mirar, y a mitad de camino le parece que baja una pluma: levanta la vista. El clérigo estira la palma, por si acaso; el mago
    la sigue con un dedo; el arquero busca arriba a su halcón. No era nada: sonríe para adentro y vuelve a lo suyo."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .80, 2.35, 4.95, 5.12); k = tramo(t, 2.55, 4.35, .55, .45); p = con(**k0)
    gi = curva([(0, 0), (.60, 0), (1.10, 13), (1.95, 14), (2.45, 2), (3.00, de(9, -16, -20)), (3.60, de(5, 4, 22)), (4.10, de(3, 9, 24)), (4.80, 0), (6.0, 0)], t); ml = curva([(0, 0), (.90, 0), (1.08, 7), (1.95, 4), (2.45, 0), (2.80, de(3, -7, -8)), (3.55, de(-2, 6, 8)), (4.2, 0), (6.0, 0)], t)
    mas(p, cadera=(.008*s, .010*b - .004, 0), giro=(0, .8*s, .5*s), torso=(-2.2*b + .7 - 1.6*k, gi*.15, .7*s), cabeza=(-1.2*b - de(9, 7, 15)*k, gi, 1.5*s2 + 1.6*k), respira=1.35*b - .20, mirada=(ml, 1.2*math.sin(TAU*t/T*2 + 1) + 5*k), parpadoD=.80*par - .08*k, parpadoI=.80*par - .08*k, cejaD=.12*k, cejaI=.12*k, pupila=.55*k, sonrie=(.30*campana(t, 4.65, .75), .30*campana(t, 4.65, .75)),
        orejaD=(-6*k, 0, 26*campana(t, .72, .22) + 14*campana(t, 5.2, .15)), orejaI=(0, -3*k, 6*campana(t, 5.3, .15)), cola=(2 + 3*b, 8*s + 4*math.sin(TAU*t/T*2 + .7), 24*campana(t, 2.2, .34) - 20*campana(t, 5.35, .30)), nariz=-2.5*campana(t, 1.75, .2), manoD=mm(.004*s, .008*b, .010*s2))
    if ARCO: mas(p, manoI=mm(-.003*s, .006*b, 0))
    if CL == 'clerigo': p['manoD'][:] = mezcla_mano(p['manoD'], np.array(PALMA_D) + np.array(mm(0, .010*b, 0)), k)
    if CL == 'mago': q = V(.440 + .06*math.sin(TAU*(t - 2.55)/1.8), 1.150 + .05*math.sin(TAU*(t - 2.55)/.9), .430); p['manoD'][:] = mezcla_mano(p['manoD'], palma('D', q, (-.05, .92, .38), (-.35, -.20, .90), .22, 'T', polo=(1.0, -.9, -.2), pulgar=.3), k)
    return p
T_GUA = 1.60
GUARDIA = de(dict(Q=(-.520, 1.055, .400), eje=(-.16, .95, .24), frente=(.90, 0, .45)), dict(Q=(-.530, 1.075, .420), eje=(-.13, .93, .32), frente=(.94, .1, .30)), dict(Q=(-.060, 1.030, .680), fr=(-.04, -.34, .94), alto=(.56, .78, .28), t=.055))
ABIERTA = lambda y=0.0, z=0.0, x=0.0, ci=.30: palma('D', (.350*KB + x, 1.080 + y, .620*KB + z), (-.06, .74, .66), (-.08, -.62, .78), ci, 'R', polo=(1.0, -.75, -.35), pulgar=.05)          # la mano abierta hacia el otro
def _arma_guardia(b=0.0, w=0.0):
    if ARCO: g = GUARDIA; return tiro(V(*g['Q']) + V(.006*w, .016*b, .008*w), V(*g['fr']) + V(-.03*w, .03*b, 0), g['alto'], g['t'] + .018*b, True)
    g = GUARDIA; return arma(V(*g['Q']) + V(.006*w, .014*b, .006*w), g['eje'], g['frente'], d=(.42, .1, .90), polo=(1.0, -.70, -.40))
def GU(**k):
    """En guardia: las piernas abiertas y el arma lista. El clérigo adelanta la palma, para cubrir; el mago, las garras; el arquero, de costado, con la flecha puesta y apuntando abajo."""
    return con(**{**dict(cadera=(-.010, -.100, -.020), giro=(4, de(-20, -22, 34), 0), torso=(7, de(-4, -4, 10), 0), cabeza=(4, 2, de(3, -3, -2)), parpadoD=.30, parpadoI=.30, cenoD=de(4, 9, 8), cenoI=de(4, 9, 8), sonrie=(0, 0), grune=(.12, .12), pieD=pie(.050, 0, .215, 0, 8) if not ARCO else pie(.085, 0, -.200, 7, 46), pieI=pie(-.080, 0, -.200, 7, -40) if not ARCO else pie(-.050, 0, .215, 0, -6), manoD=ABIERTA(), colaF=(.25, 0, 0, .15), cola=(8, de(0, 0, -30), 0),
                      orejaD=(OREJAS['orejaD'][0] + 8, OREJAS['orejaD'][1] + 3, OREJAS['orejaD'][2]), orejaI=(OREJAS['orejaI'][0] + 8, OREJAS['orejaI'][1], OREJAS['orejaI'][2]), llama=1.15), **_arma_guardia(), **k})
def p_guardia(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(**_arma_guardia(b, w)); mas(p, cadera=(.010*w, -.022*b, .008*w), giro=(0, 1.6*w, 0), torso=(1.4*b, 0, .7*w), cabeza=(-1.2*b, -1.6*w, .9*w), respira=1.2*b, cola=(3*b, 13*w, 10*math.sin(a + .8)), parpadoD=.52*campana(t, 1.10, .08), parpadoI=.52*campana(t, 1.10, .08), llama=.18*b)
    if not ARCO: mas(p, manoD=(.010*math.sin(a + .5), .018*b, .014*w, *[0]*6, .10*b, *[0]*7))
    return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma
T_LIB = 6.0
def _libre(p, **k):
    p['manoI'][:] = SUELTA; p['desliza'][0] = p['rueda'][0] = p['tensa'][0] = 0.0; p['dosm'][0] = 0; p['fle'][:] = (0, 1, 0)
    for a, v in k.items(): p[a][:] = v
    return p
def p_libre(t): p = p_idle(t, manoD=SUELTA_D); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); _libre(p, manoI=CADERA_I); mas(p, manoI=mm(-.004*s, .006*b, .004*s)); return p
def GL(**k):
    """En guardia sin arma: las dos manos abiertas, con las garras listas."""
    b = dict(giro=(4, -22, 0), torso=(7, -4, 0), pieD=pie(.050, 0, .215, 0, 8), pieI=pie(-.080, 0, -.200, 7, -40)); return con(GU(), **{**b, **dict(desliza=0, rueda=0, tensa=0, fle=(0, 1, 0), dosm=(0, .15, 0, 0, 1), manoD=ABIERTA(), manoI=palma('I', (-.300*KB, 1.020, .500*KB), (.12, .55, .82), (.10, -.75, .60), .35, 'R', polo=(1.0, -.70, -.35), pulgar=.05)), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q, g = p_guardia(t), G0(); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', 'desliza', 'rueda', 'dosm', 'tensa', 'fle', 'pieD', 'pieI', 'espL'): p[k] = p[k] + (q[k] - g[k])
    mas(p, manoI=(.010*w, .022*(1 - b), -.016*w, *[0]*6, .10*(1 - b), *[0]*7), manoD=(.010*math.sin(a + .5), .018*b, .014*w, *[0]*6, .10*b, *[0]*7)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM, AP_CAM = .88, .335, .60                                                                                   # 1,0 bloque por segundo
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso: k = 0 atrás, 1 adelante."""
    c = mz(V(.470*KB + abre, .880, -.150), V(.375*KB + abre, .990, .400), k); a = mz(V(-.20, .35, .92), V(-.35, .55, .40), k); d = mz(V(-.02, -.90, .42), V(-.22, .10, .96), k); return palma('D', c, d, mz(V(-1, 0, .1), V(-.85, -.50, 0), k), .35, 'T', polo=(.85, -.35, -1.0), pulgar=.3)
def _apoyo(u):
    """La contera en el ciclo: apoya cuando apoya la pierna izquierda y va hacia atrás con el suelo; en el aire vuelve adelante."""
    u %= 1.0; ap = .56
    if u < ap: k = u/ap; return A_CAM*ap/AP_CAM*(1 - 2*k), 0.0
    k = (u - ap)/(1 - ap); A = A_CAM*ap/AP_CAM; return -A + 2*A*(k - .10*math.sin(TAU*k)), .085*math.sin(math.pi*k)**1.1
def p_caminar(t):
    """El clérigo camina como en procesión, con la cabeza quieta; el mago, dando saltitos, porque va pensando en otra cosa; el arquero, sin ruido y mirando a los lados. Los dos primeros plantan el bastón a cada paso de la izquierda."""
    T = T_CAM; u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); z, y = _apoyo(u); k = de(.8, 1.5, 1.0); bo = de(.7, 1.6, .6)
    if ARCO: w = arma(V(-.575, .930, .235) + V(-.010*st, .012*h, .050*c), (-.10, 1, .12 + .06*c), (-.92, 0, .55), d=(.35, 0, 1), polo=(1.0, -.6, -.5))
    else: x0 = PLANTADO['Q'][0]; ft = V(x0 - .010, y, .300 + z); w = arma(ft, V(x0 - .060, 1.0, .290 + .30*z) - V(x0 - .010, 0, .300 + z), PLANTADO['fr'], ug=.020, uq=-TA, d=(.45, 0, 1), polo=(1.0, -.70, -.30))
    p = con(cadera=(0, -.040, 0), giro=(1, 0, 0), torso=(-1, 0, 0), cabeza=(-1, 0, 0), sonrie=(.25, .12), **w)
    if ARCO: mas(p, cadera=(0, -.030, 0), giro=(3, 0, 0), torso=(3, 0, 0), cabeza=(0, 7*math.sin(a - .4), 0))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .110*de(.85, 1.25, 1.0), AP_CAM, 24, 0, .014, 8, 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .110*de(.85, 1.25, 1.0), AP_CAM, 24, 0, -.014, -8, 12); p['manoD'][:] = _brazo(.5 - .40*c)
    mas(p, cadera=(.030*st*k, .024*h*bo, 0), giro=(0, -7*c, 3.6*st*k), torso=(1.1*h, 12*c, -5.0*st*k), cabeza=(-1.0*h*bo, 0, 1.4*st*k), respira=.5*h, cola=(10 + 4*h, 15*math.sin(a + 1.0), 12*math.sin(a + .2)), colaF=(.25, 0, 0, 0), viento=.5, orejaD=(3*h, 0, 0), orejaI=(3*h, 0, 0), parpadoD=.72*campana(t, .50, .07), parpadoI=.72*campana(t, .50, .07)); return p
def p_caminar_libre(t): p = p_caminar(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .40*math.cos(TAU*t/T_CAM))); return p
T_COR, A_COR = .56, .372
CORRE = de(dict(Q=(-.560*KB, .995, .260), eje=(-.18, .82, .54)), dict(Q=(-.560*KB, 1.000, .260), eje=(-.16, .80, .57)), dict(Q=(-.530*KB, .960, .300), eje=(-.42, .66, .62)))
def p_correr(t, T=T_COR, A=A_COR, k=1.0):
    """Corre inclinado, con el arma al costado apuntando adelante y las telas y la cola que se quedan atrás. Al clérigo la capa se le abre un poco, como si fuera a despegar."""
    u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); q = V(*CORRE['Q']) + V(-.015*c, .022*h, .070*c); eje = V(*CORRE['eje']) + V(0, .05*c, 0)
    p = con(cadera=(0, -.070, -.010), giro=(12*k, 0, 0), torso=(8*k, 0, 0), cabeza=(2, 0, 0), parpadoD=.24, parpadoI=.24, cenoD=-4, cenoI=-4, sonrie=(.30, .15), boca=1.5, **arma(q, eje, de((.90, .3, .2), (.90, .3, .2), (-.70, -.55, .30)), d=(.40, -.10, .90), polo=(1.0, -.55, -.60)))
    p['pieD'][:] = pie_ciclo(u, A, .30*k, .34, 38, 4, .015, 6, 30); p['pieI'][:] = pie_ciclo(u + .5, A, .30*k, .34, 38, 4, -.015, -6, 30); p['manoD'][:] = _brazo(.5 - .62*c, .03)
    mas(p, cadera=(.018*st, .050*h, 0), giro=(1.5*h, -11*c, 3.4*st), torso=(-2.8*h, 19*c, -4.6*st), cabeza=(1.2*h, 0, 1.3*st), respira=.5 + .4*h, colaF=(0, 0, 0, .80), cola=(8 + 5*math.sin(2*a + 1.2), 6*math.sin(a + 1.0), 9*math.sin(a - .4)), viento=.85*k, tela=(.28, 54), orejaD=(-14 + 4*h, 4, 0), orejaI=(-10 + 4*h, 6, 0), nariz=1.0*h, llama=-.15, alas=(20 + 5*h, .05) if CL == 'clerigo' else (0, 0)); return p
def p_correr_libre(t): p = p_correr(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .62*math.cos(TAU*t/T_COR), .03)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .40
EN_AIRE = de(dict(Q=(-.600*KB, 1.130, .250), eje=(-.20, .95, .22)), dict(Q=(-.600*KB, 1.130, .250), eje=(-.22, .94, .24)), dict(Q=(-.620*KB, 1.150, .220), eje=(-.45, .86, .20)))
def _alza(Q, eje, **k): return arma(Q, eje, PLANTADO['fr'], d=(.35, 0, .95), w='T', polo=(1.0, -.5, -.5), **k)
def AIRE(**k): return con(**{**dict(cadera=(0, .030, 0), giro=(8, 0, 0), torso=(4, 0, 0), cabeza=(6, 0, 0), parpadoD=.05, parpadoI=.05, cejaD=.12, cejaI=.12, sonrie=(.5, .4), boca=9, pieD=pie(.040, .235, .175, 0, 12, 20, 0, 1), pieI=pie(-.040, .110, -.130, 0, -12, 46, 0, 1), manoD=palma('D', (.660*KB, 1.400, .170), (.70, .60, .35), (.10, -.80, .55), .10, 'T'), colaF=(.35, 0, 0, .40), cola=(10, 0, 0), orejaD=(-8, 6 + OREJAS['orejaD'][1], 0), orejaI=(-6, 6 + OREJAS['orejaI'][1], 0), alas=(46, .30) if CL == 'clerigo' else (0, 0), **_alza(**EN_AIRE)), **k})
def p_salto():
    a = con(cadera=(0, -.155, -.020), giro=(16, 0, 0), torso=(12, 0, 0), cabeza=(-6, 0, 0), manoD=palma('D', (.520*KB, .820, -.220), (.1, -.8, -.5), (-1, 0, 0), .3, 'T'), parpadoD=.34, parpadoI=.34, **_alza((-.60*KB, 1.08, .28), (-.14, .96, .20))); b = con(cadera=(0, .060, .020), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.020, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -14, 56, 0, .6), manoD=palma('D', (.560*KB, 1.560, .200), (.35, .90, .20), (-.2, -.3, 1), .15, 'T'), sonrie=(.6, .5), boca=7, parpadoD=.05, parpadoI=.05, colaF=(0, .30, 0, .3), **_alza((-.58*KB, 1.22, .28), (-.18, .97, .14)))
    return claves([(0, a), (.09, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    T = T_AIR; a = TAU*t/T; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoD=mm(.03*math.cos(a), .05*w, .04*math.sin(a + .7)), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 12*math.cos(a), 0)); return p
def p_aterriza():
    a = con(cadera=(0, -.245, -.050), giro=(20, 0, 0), torso=(16, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.080, 0, .080, 0, 22), pieI=pie(-.080, 0, -.080, 0, -22), manoD=palma('D', (.650*KB, .900, .300), (.60, -.25, .75), (0, -1, .1), .1, 'R'), parpadoD=.55, parpadoI=.55, boca=4, sonrie=(.4, .3), colaF=(.3, 0, 0, .1), cola=(9, 0, 0), **(plantado(-.020, .040, .02, ug=-.10) if not ARCO else plantado(-.06, .06, -.03))); b = con(P0(), cadera=(-.020, .012, 0), torso=(-5, 2, -3))
    return claves([(0, AIRE()), (.075, a), (.14, a), (.29, b), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .06, V(.20, .04, .16), 3, .55, .32, base=0, abre=.45), polvo(t, .06, V(-.20, .04, -.06), 3, .55, .32, base=3, abre=.45))
T_MON = 1.2
def MO(**k):
    """Montado: sentado arriba del lomo, las piernas en V por los costados, una mano en la crin y el arma en alto. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), manoD=puño('D', (.150, .950, .500), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), sonrie=(.4, .2), colaF=(0, 0, 0, .60), cola=(10, 0, 0), **(arma((-.600*KB, 1.000, .330), (-.16, .96, .20), PLANTADO['fr'], d=(.35, 0, .95), w='T', ug=-.55, uq=-.55, polo=(1.0, -.6, -.4)) if not ARCO else arma((-.600*KB, 1.210, .400), (-.34, .66, .66), (-.30, .60, -.74), d=(.30, .1, .95), w='T', polo=(1.0, -.5, -.5)))), **k})
def p_monta(t): T = T_MON*2; b = aire(t, T); s = seno(t, T); p = MO(); mas(p, torso=(-2*b, 0, 1.0*s), cabeza=(-1.0*b, 6*s, 1.2*s), respira=1.1*b, cola=(3*b, 9*s, 6*s), parpadoD=.75*parpadeo(t, 1.5), parpadoI=.75*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = MO(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), parpadoD=.24, parpadoI=.24, cenoD=-3, cenoI=-3, sonrie=(.6, .4), boca=4, viento=3.4, tela=(.30, 64)); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, -.02*h, .03*h), manoI=mm(-.05, .11 + .02*h, -.02), cola=(9*math.sin(a + 1), 4*h, 0), orejaD=(-12 + 3*h, 0, 0), orejaI=(-9 + 3*h, 0, 0)); return p


# ------------------------------------------------------------------------------ armarlo todo
def agarra(p, e, w):
    """La mano izquierda sigue al bastón según dónde quedó la derecha."""
    q, o = p['manoI'], p['manoD']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; Q = q[:3] + RM @ e.agarre['I'] + a*(float(p['dosm'][1]) + float(p['desliza'][0])); dd = p['dosm'][2:5]; dd = dd - a*np.dot(dd, a); dd = uni(dd) if np.linalg.norm(dd) > .03 else marco(a)[0]; RD = M_(a, cruz(dd, a)); c = Q - RD @ e.ma['D']['M'].T @ e.agarre['D']
    R0 = M_(uni(o[3:6]), cruz(uni(o[6:9]), uni(o[3:6]))); R = mezcla_giro(R0, RD, w); o[:3] = o[:3]*(1 - w) + c*w; o[3:6], o[6:9] = R[:, 0], R[:, 2]; o[9] = o[9]*(1 - w) + w; o[10:13] = o[10:13]*(1 - w) + q[10:13]*w
def base():
    T = 'todos'; L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-', T), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-', T), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-', CL), ('Correr_loop', T_COR, p_correr, None, 30, '-', CL), ('Salto', T_SAL, p_salto(), None, 30, '-', CL), ('Aire_loop', T_AIR, p_aire, None, 30, '-', CL),
                      ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I'), CL), ('Monta_loop', T_MON*2, p_monta, None, 30, '-', CL), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-', CL)]
    if CL == 'clerigo': return L + [('Libre_loop', T_IDLE, p_libre, None, 30, '-', T), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-', T), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-', T), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-', T)]
    return [(suyo(n), *q, CL) for n, *q, _ in L]
ARCHIVOS = ('angora_clips', 'angora_pelea', 'angora_gestos', 'angora_clerigo', 'angora_mago', 'angora_arquero')
def lee(c):
    """Las animaciones de una clase: este archivo y los que lo acompañan, leídos de nuevo con sus números."""
    antes = {n: sys.modules.pop(n, None) for n in ARCHIVOS}; QUE[0] = c; AQUI = os.path.dirname(os.path.abspath(__file__))
    try: K = importlib.import_module('angora_clips'); return K, K.base() + [q for n in ('angora_pelea', 'angora_gestos', 'angora_' + c) if os.path.exists(os.path.join(AQUI, n + '.py')) for q in importlib.import_module(n).clips()]
    finally:
        QUE[0] = 'clerigo'
        for n in ARCHIVOS: sys.modules.pop(n, None)
        sys.modules.update({n: q for n, q in antes.items() if q is not None})
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve, de quién es)."""
    def T_(K, f, T):
        def g(t):
            e.tic, e.largo = t, T; p = e.despeja(f(t)); w = suave(min(1.0, max(0.0, (float(p['dosm'][0]) - .55)/.40)))
            if w > 0 and not K.ARCO: agarra(p, e, w)
            return p
        g.sola = f; return g
    def corta(f, T, si):
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, G_, np.asarray(s, float)*k) for n, (x, G_, s) in d.items()}
        return g
    return [(n, T, T_(K, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u, c) for K, L in (lee(c) for c in G.CLASES) for n, T, f, fx, fps, u, c in L]
SIGUE = {'Cae': 'Caido_loop', 'Se_duerme': 'Dormido_loop', 'Se_sienta': 'Sentado_loop'}
REPOSO = {c: {'I': f'Idle{x}_loop', 'G': f'Guardia{x}_loop', 'L': 'Libre_loop', 'K': 'Guardia_libre_loop'} for c, x in (('todos', ''), ('clerigo', ''), ('mago', '_m'), ('arquero', '_a'))}

def _mezcla_hueso(a, b, k, e0):
    r = {}
    if 'r' in a or 'r' in b: r['r'] = mezcla_giro(np.asarray(a.get('r', I3), float), np.asarray(b.get('r', I3), float), k)
    if a.get('t') is not None or b.get('t') is not None: r['t'] = np.asarray(a.get('t', (0, 0, 0)), float)*(1 - k) + np.asarray(b.get('t', (0, 0, 0)), float)*k
    if 's' in a or 's' in b: r['s'] = np.asarray(a.get('s', e0), float)*(1 - k) + np.asarray(b.get('s', e0), float)*k
    return r
EMPALMES = (('Se_para', 'Sentado_loop', None), ('Se_duerme', 'Sentado_loop', None), ('Despierta', 'Dormido_loop', 'Sentado_loop'), ('Levanta', 'Caido_loop', None))
def _mundo(n, P, piezas, e):
    """(giro, lugar) de una pieza en el mundo con los huesos en P."""
    ca = []
    while n: ca.append(n); n = piezas[n]['padre']
    W, x, pa = I3, np.zeros(3), None
    for h in reversed(ca): q = P.get(h, {}); d = np.asarray(piezas[h]['pivote'], float) - (np.asarray(piezas[pa]['pivote'], float) if pa else 0); x = x + W @ (d*e + np.asarray(q.get('t', (0, 0, 0)), float)); W = W @ np.asarray(q.get('r', I3), float); pa = h
    return W, x
def empalma(z, piezas, efectos, e, dura=.32):
    """Lo que cuelga llega distinto a cada clip: en el primer tercio de segundo sale de como lo dejó el bucle de antes, y en el último va a como lo espera el de después. El arma no: está suelta en el mundo, y ahí se queda aunque la mano de la que cuelga se mueva. z: {clip: (T, [poses])}."""
    for n, d_, a in EMPALMES:
        if n not in z: continue
        T, P = z[n]; k = len(P) - 1
        for i in range(k + 1):
            t = T*i/k
            for b, w in ((d_, suave(t/dura)), (a, suave((T - t)/dura))):
                if b is None or w >= 1 or b not in z: continue
                Q = z[b][1][0]; Wm, xm = _mundo('Mandoble', P[i], piezas, e); P[i] = {h: _mezcla_hueso(Q.get(h, {}), P[i].get(h, {}), w, piezas[h]['escala']) if h not in efectos else P[i].get(h, {}) for h in P[i].keys() | (Q.keys() - efectos)}
                Wh, xh = _mundo('ManoI', P[i], piezas, e); P[i]['Mandoble'] = {**P[i]['Mandoble'], 'r': Wh.T @ Wm, 't': Wh.T @ (xm - xh) - (np.asarray(piezas['Mandoble']['pivote'], float) - np.asarray(piezas['ManoI']['pivote'], float))*e}
    return z
SUAVES = {'Cae': .055, 'Levanta': .035}                          # segundos: la cola, apretada entre el cuerpo y el suelo, tiembla; aquí se promedia con sus vecinos
def suaviza(P, T, huesos, s):
    """Promedia en el tiempo el giro de esos huesos; el primer y el último cuadro quedan como estaban."""
    n = len(P); dt = T/(n - 1); r = max(1, int(round(2.5*s/dt))); w = np.exp(-.5*(np.arange(-r, r + 1)*dt/s)**2)
    for h in huesos:
        if h not in P[0]: continue
        R = np.array([np.asarray(p.get(h, {}).get('r', I3), float) for p in P]); S_ = []
        for i in range(n):
            k = min(i, n - 1 - i, r)
            if k == 0: S_.append(R[i]); continue
            q = (w[r - k:r + k + 1, None, None]*R[i - k:i + k + 1]).sum(0); u, _, v = np.linalg.svd(q); S_.append(u @ v)
        for p, q in zip(P, S_): p[h] = {**p.get(h, {}), 'r': q}
_G = {}
def _hornea(nombres):
    m, R = _G['m'], _G['R']; e = esqueleto(m, R); E_['e'] = e; I_ = {}; base_ = _G['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in nombres:
        _, T, f, fx, fps, u, c = T_[n]; e.clase = c; ine = I_[c] if c in I_ else I_.setdefault(c, inercia(m, e, R, c)); sale, llega = (None, None) if isinstance(u, str) else (base_.get(REPOSO[c].get(x)) for x in u); m.clips.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, _G['escala'], sigue=False, llega=llega, sale=sale, entra=.12); out.append((n, T, q, fps))
        if SIGUE.get(n) in _G['faltan']: n2 = SIGUE[n]; _, T2, f2, fx2, fps2, *_r = T_[n2]; m.clips.clear(); q = hornear(m, e, ine, n2, T2, f2, fps2, fx2, _G['escala'], sigue=True, calienta=T2*2); out.append((n2, T2, q, fps2))
    return out
PROCESOS = 2
def animar(m, R, escala, solo=None, guarda=None):
    """solo: hornea nada más que esos clips (y los reposos de donde salen). guarda: archivo donde dejar los reposos ya horneados."""
    if abs(m.escala - 1) > 1e-6: raise ValueError('hay que animar con el modelo en sus medidas de modelar, antes de achicarlo')
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m); todos = clips(e, R); assert len({q[0] for q in todos}) == len(todos), 'dos animaciones con el mismo nombre'
    pide = [q for q in todos if solo is None or q[0].replace('_loop', '') in solo]; BA = {REPOSO[q[6]][x] for q in pide if not isinstance(q[5], str) for x in q[5] if x in REPOSO[q[6]]}; falta = [(q[0], q[1]) for q in todos if q in pide or q[0] in BA]; _G.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta}); R0 = None
    def reparte(L):
        g, w = [[] for _ in range(PROCESOS)], [0]*PROCESOS
        for n, T in sorted(L, key=lambda q: -q[1]): i = w.index(min(w)); g[i].append(n); w[i] += T + (1.2 if not n.endswith('_loop') else 3.4 + T)
        with multiprocessing.get_context('fork').Pool(PROCESOS) as po: return {n: (T, z, fps) for L in po.map(_hornea, [q for q in g if q], chunksize=1) for n, T, z, fps in L}
    if guarda and os.path.exists(guarda): R0 = pickle.load(open(guarda, 'rb'))
    if R0 is None:
        R0 = reparte([(n, T) for n, T in falta if n in BA]) if BA else {}
        if guarda: pickle.dump(R0, open(guarda, 'wb'))
    for n in BA: _G['base'][n] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in R0[n][1][0].items()}
    m.clips.clear(); H = reparte([(n, T) for n, T in falta if n not in BA and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in _G['faltan'])]); H.update(R0)
    empalma({n: (H[n][0], H[n][1]) for n in H}, m.piezas, set(R.efectos_de(m)), escala); [suaviza(H[n][1], H[n][0], [f'Cola{i}' for i in range(R.N_COLA)], s) for n, s in SUAVES.items() if n in H]; m.de_quien = {q[0]: q[6] for q in todos}
    for n, T in falta: T, z, fps = H[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e
