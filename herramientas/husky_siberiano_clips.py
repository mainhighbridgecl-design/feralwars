"""Animaciones del Husky siberiano jugable: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en husky_siberiano_huesos.py; los golpes y
las habilidades del Ninja, en husky_siberiano_pelea.py; lo que siente y hace cuando nadie lo mira, en husky_siberiano_gestos.py; lo del Brujo y lo del Berserker, en
husky_siberiano_brujo.py y husky_siberiano_berserker.py.

Quién es: el ninja más callado del norte, hasta que abre la boca. No sabe guardar secretos: cuando se está aguantando uno se le dobla la oreja izquierda, infla el pecho y le
tiembla la cola. Camina agachado y sin ruido, borrando sus huellas con la cola; corre con los brazos atrás y la bufanda al viento. La máscara es para pelear: para acordarse
de no hablar. Es serio unos cuatro segundos seguidos.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (la espada al hombro), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia_libre; y los de las otras clases, 'b' = Idle_b y
'h' = Guardia_b (Brujo), 'j' = Idle_k y 'q' = Guardia_k (Berserker). Los nombres sin apellido son los del juego; con «_b» y «_k» van los mismos con el báculo y con las dos
hachas: el juego los pone en lugar de los de siempre (personaje_vivo.gd).
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
import husky_siberiano_huesos as H
from husky_siberiano_huesos import *
from husky_siberiano_copias import copia, COPIAS
from husky_siberiano_traduce import KE
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido
CL = copia('maine_coon_clips', maine_coon_huesos=H)                                                                     # del Maine Coon, solo el oficio: agarrar, hornear
E_, _FI, mm, palma, puño, en_cab, en_hoja, palma_c, junta, fijo, nace, espejo_ = (getattr(CL, n) for n in ('E_', '_FI', 'mm', 'palma', 'puño', 'en_cab', 'en_hoja', 'palma_c', 'junta', 'fijo', 'nace', 'espejo_'))
CL.HOM = {'D': V(.346, 1.286, 0), 'I': V(-.346, 1.286, 0)}
def _filo(d1, a, filo): f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); return math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f)))
def espada(Q, eje, filo=None, **k):
    """Como la de todos, pero el filo (o la curva del báculo) mira justo hacia donde se le pide: ninguna de sus armas tiene dos filos."""
    r = CL.espada(Q, eje, None, **k)
    if filo is not None: r['rueda'] = _filo(np.array(r['manoI'][6:9], float), uni(np.array(eje, float)), filo)
    return r
def hacha2(Q, eje, filo, d=None, polo=(.95, -.60, -.45), w='R', ug=0.0):
    """La otra hacha, en la mano izquierda: lo mismo que espada()."""
    e = E_['e']; a = uni(np.array(eje, float)); Q = np.array(Q, float) + a*ug; dd = CL._dedos('D', Q, a, d); RM = M_(a, cruz(dd, a)) @ e.ma['D']['M'].T; return dict(manoD=mano(Q - RM @ e.agarre['D'], a, dd, 1.0, w, polo), rueda2=_filo(dd, a, filo), desliza2=-ug)
def en_hacha2(W, pos, u, x=0.0): e = E_['e']; return pos['Hacha2'] + W['Hacha2'] @ (e.ma['D']['s']*u + e.ma['D']['d']*x)
def en_copo(W, pos): return pos['Shuriken']
S_ = lambda t, T, f=0.0: math.sin(TAU*(t/T + f))
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)

# ------------------------------------------------------------------------------ los reposos
AL_HOMBRO = dict(Q=(-.500, 1.010, .330), eje=(-.20, .74, -.60), filo=(-.90, -.30, .20), d=(.55, .10, .80), polo=(1.0, -.5, -.5), w='T')      # la espada descansa en su hombro derecho
CON_COPO = mano((.600, .905, .260), (-.35, .75, .55), (.35, -.10, .93), .62, 'T', polo=(1.0, -.5, -.6))                   # y el copo, entre los dedos y el pulgar
SUELTA_D, SUELTA = mano((.560, .785, .135), (-.30, .30, .90), (.12, -.98, .15), .30, 'T', polo=(1.0, -.2, -.7)), mano((-.560, .785, .135), (.30, .30, .90), (-.12, -.98, .15), .30, 'T', polo=(1.0, -.2, -.7))
BASE = dict(cadera=(.012, -.022, 0), giro=(1, 6, 0), torso=(0, 4, -2), cabeza=(-2, 0, 4), boca=0, lengua=(0, 0), sonrie=(.70, .25), parpB=(.05, .05), parpadoD=.08, parpadoI=.14, cejaD=.04, cejaI=0, cenoD=-3, cenoI=3, pieD=PZ(.060, .050, 18), pieI=PZ(-.060, -.020, -26), manoD=CON_COPO, manoI=SUELTA,
            **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'lengua', 'parpB')})
con_, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
def con(b=None, **k):
    """La postura con cambios. Ninguna de sus armas se toma a dos manos, salvo que se pida (dosm)."""
    return con_(b, **k)
CL.con, CL.mas, CL.claves = con, mas, claves
def QUI(p=None, **k):
    """La postura de reposo con la espada ya en el hombro (hace falta el esqueleto para calcularla)."""
    q = con(p)
    if p is None: q = con(q, **espada(**AL_HOMBRO))
    return con(q, **k)
SERIO = dict(boca=0, masc=1.0, sonrie=(0, 0), parpB=(.12, .12), cenoD=16, cenoI=16, cejaD=-.05, cejaI=-.05, parpadoD=.22, parpadoI=.22, dobla=(0, 0))      # cuando va en serio: la máscara arriba y callado
FELIZ = dict(boca=18, lengua=(.5, .35), sonrie=(1, 1), parpB=(.50, .50), cejaD=.10, cejaI=.10, cenoD=-7, cenoI=-7)
DERECHO = dict(cadera=(0, -.018, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0))
def mece(p, t, T, k=1.0, fase=0.0):
    """La hoz, que se balancea despacio: la base primero y la punta después."""
    mas(p, cola=(2.0*k*S_(t, T, fase + .12), 7*k*S_(t, T, fase), 9*k*S_(t, T, fase - .16))); return p
def se_le_escapa(p, t, k=1.0, hz=3.6, am=20):
    """Un ninja no menea la cola. Se le escapa."""
    p['cola'][1] += am*k*math.sin(TAU*t*hz); p['cola'][2] += .7*am*k*math.sin(TAU*t*hz - 1.0); p['giro'][1] += 1.6*k*math.sin(TAU*t*hz + .6); return p
def secreto(p, t, k):
    """Se está aguantando un secreto (k de 0 a 1): se le dobla la oreja, los hombros le suben, los ojos van y vienen y tirita entero."""
    if k <= 0: return p
    w = math.sin(TAU*t*9.0); mas(p, dobla=(.95*k, .12*k), sonrie=(-1.1*k, -.75*k), cejaD=.13*k, cejaI=.13*k, cenoD=-9*k, cenoI=-12*k, parpadoD=-.12*k, parpadoI=-.16*k, pupila=-.24*k, mirada=(8.5*k*math.sin(TAU*t*1.55), 2*k), hombroD=(9*k, 0), hombroI=(9*k, 0), torso=(-3.0*k, .5*k*w, 0), cabeza=(2.5*k, .8*k*w, 0), cola=(5*k, 1.4*k*w, 7*k*math.sin(TAU*t*8.0 - 1)), respira=1.6*k, gola=.10*k, rubor=.55*k); return p

T_IDLE = 6.0
def p_idle(t):
    """La espada al hombro y un copo entre los dedos, haciéndose el que no le importa. De pronto se acuerda de un secreto: se le dobla la oreja, tirita… y se lo traga. Uf."""
    T = T_IDLE; b = aire(t, T/2, .45); s = S_(t, T); s2 = S_(t, T/2, .1); par = parpadeo(t, .60, 1.72, 4.62, 5.50); p = QUI(); k = tramo(t, 2.35, 4.15, .28, .12); f = tramo(t, 4.22, 4.75, .10, .28)
    gi = curva([(0, 0), (.35, 0), (.85, -20), (1.60, -21), (2.10, 10), (2.45, 5), (4.15, 0), (4.5, 6), (5.2, 13), (6.0, 0)], t); ca = curva([(0, 0), (.85, -2), (1.6, -2), (2.1, 0), (4.1, 2), (4.35, 9), (4.9, 2), (6.0, 0)], t); ml = curva([(0, 0), (.6, 0), (.80, -8), (1.6, -5), (1.95, 9), (2.4, 0), (4.4, 0), (5.0, 5), (6.0, 0)], t)
    mas(p, cadera=(.006*s, .009*b - .004 - .012*f, 0), giro=(0, .8*s, .4*s), torso=(-1.8*b + .8 + 4.5*f, gi*.10, -.8*s), cabeza=(ca - .8*b, gi, 1.6*s2 - 3*f), respira=1.2*b - .2 - .8*f, mirada=(ml, 0), parpadoD=.92*par + .30*f, parpadoI=.92*par + .30*f, boca=5.5*f, sonrie=(-.3*f, 0), hombroD=(-4*f, 0), hombroI=(-4*f, 0), manoD=mm(.004*s, .006*b, .004*s), gola=.03*b, orejaD=(-10*campana(t, 1.05, .12), 0, 0), orejaI=(-12*campana(t, 5.05, .13), 0, 10*campana(t, 1.35, .15)), nariz=-2.5*campana(t, 5.35, .14) - 2.5*campana(t, 5.62, .12))
    secreto(p, t, k); mece(p, t, T/2, .85*(1 - k)); return p

T_GUA = 1.60
G_ESP = dict(Q=(-.560, 1.060, .110), eje=(-.60, .76, -.20), filo=(-.76, -.62, .10), d=(.45, .25, .85), polo=(1.0, -.5, -.4))
COPO_G = mano((.500, 1.130, .450), (-.30, .72, .60), (-.18, .55, .82), .62, 'R', polo=(1.0, -.7, -.3))
def GU(**k):
    """En guardia: agachado, de lado, el copo adelante y la espada atrás. La máscara arriba: por una vez, callado."""
    return con(**{**dict(cadera=(0, -.130, -.010), giro=(5, -20, 0), torso=(8, -6, 0), cabeza=(2, 3, -3), pieD=PZ(.110, .215, 20), pieI=PZ(-.150, -.215, -50, talon=4), gola=.10, cola=(6, 0, 0), manoD=COPO_G, **SERIO), **espada(**G_ESP), **k})
def p_guardia(t):
    """Se mueve como el agua: baja, corre el peso y la espada dibuja una hoz detrás de él. Solo la punta de la cola lo delata."""
    T = T_GUA; a = TAU*t/T; w, c = math.sin(a), math.cos(a); b = .5 - .5*c; q = {**G_ESP, 'Q': tuple(V(*G_ESP['Q']) + V(.010*w, .010*c, -.008*w)), 'eje': (-.60 + .05*w, .76 + .03*c, -.20 - .06*w)}; p = GU(**espada(**q)); mas(p, cadera=(.018*w, -.018*b, .010*c), giro=(0, 2.2*w, .8*w), torso=(1.4*b, -1.0*w, 0), cabeza=(-1.2*b, -1.6*w, .8*w), respira=1.2*b, gola=.04*b, manoD=mm(.014*w, .012*c, .010*w), parpadoD=.75*campana(t, 1.10, .08), parpadoI=.75*campana(t, 1.10, .08), cola=(2*b, 5*w, 14*math.sin(2*a)), viento=.25); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: los mismos reposos con las manos libres
NADA_ = dict(desliza=0, rueda=0, rueda2=0, desliza2=0, shu=0, dosm=(0, -.115, 0, 0, 1))                                    # no lleva nada
TAPA_BOCA = dict(c=(.045, 1.520, .640), d=(-.96, .22, .10), n=(0, .05, -1), cierra=.12, w='C', polo=(1.0, -.75, .05))        # la pata que le tapa el hocico
def LIB(**k): return con(**{**NADA_, **dict(manoD=SUELTA_D, manoI=SUELTA), **k})
def _libre(p, **k):
    for a, v in {**NADA_, **dict(manoI=SUELTA), **k}.items(): p[a][:] = v
    return p
def p_libre(t):
    """Con las manos vacías hace lo mismo, pero el secreto se lo tapa con la pata."""
    T = T_IDLE; p = p_idle(t); b = aire(t, T/2, .45); s = S_(t, T); k = tramo(t, 2.30, 4.12, .26, .24); m_ = palma('D', **TAPA_BOCA); q = np.array(SUELTA_D, float) + np.array(mm(-.004*s, .006*b, .010*s)); r = q*(1 - k) + np.array(m_)*k
    if 0 < k < 1:                                                                                                       # la mano sube por delante, no a través del pecho
        a = mezcla_giro(M_(q[3:6], cruz(q[6:9], q[3:6])), M_(np.array(m_[3:6]), cruz(np.array(m_[6:9]), np.array(m_[3:6]))), k); r[3:6], r[6:9] = a[:, 0], a[:, 2]; r[0] += .16*math.sin(math.pi*k); r[2] += .10*math.sin(math.pi*k)
    _libre(p, manoD=r); mas(p, manoI=mm(-.006*s, .006*b, .012*s)); return p
def GL(**k):
    """En guardia sin arma: el sello con las dos manos, los dedos arriba. Lo vio en alguna parte y le sale bastante bien."""
    return con(GU(), **{**NADA_, **dict(manoD=palma('D', (.050, 1.180, .560), (.02, 1, .10), (-1, 0, .1), .30, 'R', polo=(1.0, -.55, -.2)), manoI=palma('I', (-.050, 1.085, .540), (-.02, 1, .10), (1, 0, .1), .30, 'R', polo=(1.0, -.55, -.2))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', *NADA_): p[k] = q[k]
    mas(p, manoD=mm(.006*w, .008*math.cos(a), .004*w), manoI=mm(.006*w, .008*math.cos(a), .004*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .88, .335                                                                                                # la misma velocidad que todos: 1,0 bloque por segundo, sin contar su porte
T_COR, A_COR = .56, .372                                                                                                # y 3,0
def _pasos(p, u, A, alto, apoyo, talon, puntas, x, gi, lanza): p['pieD'][:] = pie_ciclo(u, A, alto, apoyo, talon, puntas, x, gi, lanza); p['pieI'][:] = pie_ciclo(u + .5, A, alto, apoyo, talon, puntas, -x, -gi, lanza)
def camina(t, sigilo=1.0, **k):
    """En puntillas, agachado y con las rodillas altas: la cabeza no sube ni baja, y la cola va barriendo las huellas."""
    T = T_CAM; u = t/T; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); g = sigilo; p = con(**{**dict(cadera=(0, -.040 - .055*g, 0), giro=(1 + 5*g, 0, 0), torso=(1 + 4*g, 0, 0), cabeza=(0, 0, 0)), **k}); _pasos(p, u, A_CAM, .110 + .045*g, .60, 26 - 10*g, 2 + 14*g, -.030*g, 6, 14 + 6*g)
    mas(p, cadera=(.030*st, (.026 - .018*g)*h, 0), giro=(0, -7*c, 3.6*st), torso=(.8*h, 11*c, -5.0*st), cabeza=(0, 4*g*math.sin(a), 1.6*st), respira=.5*h, gola=.02*h, viento=.35, colaF=(0, 0, 0, 0, .86*g), cola=(2*h, 20*g*math.sin(a) + 6*(1 - g)*math.sin(a + 1), 13*g*math.sin(a - .9)), parpadoD=.8*campana(t, .50, .07), parpadoI=.8*campana(t, .50, .07)); return p, u, c, h, st
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso: k = 0 atrás, 1 adelante."""
    c = mz(V(.560 + abre, .830, -.180), V(.420, .990, .440), k); a = mz(V(-.20, .55, .80), V(-.35, .62, -.70), k); d = mz(V(-.05, -.75, .66), V(-.30, .62, .72), k); return puño('D', c, a, d, 'T', polo=(.80, -.30, -1.0))
def p_caminar(t):
    """La espada, acostada hacia atrás bajo el brazo, para que nadie la vea brillar."""
    p, u, c, h, st = camina(t); m_ = espada((-.560, .850 + .010*h, -.020 - .040*c), (-.34, .16 + .03*math.sin(TAU*u), -.94), (-.25, -.95, -.1), d=(.15, -.90, .25), polo=(1.0, -.20, -.80))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = np.array(CON_COPO, float) + np.array(mm(-.030, .030 - .020*c, .040 - .070*c)); return p
def p_caminar_libre(t): p, u, c, h, st = camina(t); return _libre(p, manoD=_brazo(.5 - .40*c), manoI=espejo_(_brazo(.5 + .40*c)))
def corre(t, k_=1.0, **k):
    """El cuerpo al correr: la cabeza adelante, quieta como la de quien no quiere que lo oigan, y todo lo demás atrás."""
    T = T_COR; u = t/T; a = TAU*u; c = math.cos(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(**{**dict(cadera=(0, -.090, -.010), giro=(17, 0, 0), torso=(13, 0, 0), cabeza=(3, 0, 0), sonrie=(.85, .5), parpadoD=.05, parpadoI=.05, cejaD=.02, cejaI=.02), **k}); _pasos(p, u, A_COR, .29, .34, 40, 8, -.020, 4, 34)
    mas(p, cadera=(.012*st, .046*h, 0), giro=(1.4*h, -9*c, 2.8*st), torso=(-2.6*h, 13*c*k_, -3.6*st), cabeza=(1.2*h, 0, 1.0*st), respira=.5 + .4*h, gola=.05 + .04*h, colaF=(0, 0, 0, .80, 0), cola=(4*math.sin(2*a + 1.2), 6*math.sin(a + 1.0), 9*math.sin(a - .4)), viento=1.0, tela=(.30, 46), orejaD=(-13 + 4*h, 0, 0), orejaI=(-13 + 4*h, 0, 0), falda=.05 + .05*h, nariz=1.0*h); return p, u, c, h, st
def _atras(l, u, c, h):
    """La mano que va atrás, abierta, como un ala."""
    sg = 1 if l == 'D' else -1; q = palma('D', (.565 + .020*h, 1.030 + .030*h, -.440 + .040*sg*c), (.24, .10, -.96), (-.20, -.95, -.10), .22, 'T', polo=(.70, .55, -.35)); return q if l == 'D' else espejo_(q)
def p_correr(t):
    """Los dos brazos atrás, la espada volando paralela al suelo y la bufanda larga, larga."""
    p, u, c, h, st = corre(t); m_ = espada((-.560 - .010*h, 1.050 + .030*h, -.330 - .040*c), (-.36, .24 + .06*math.sin(TAU*u - .3), -.90), (-.30, -.90, -.1), d=(-.20, -.30, -.40), w='T', polo=(.70, .55, -.35))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _atras('D', u, c, h); return p
def p_correr_libre(t): p, u, c, h, st = corre(t); return _libre(p, manoD=_atras('D', u, c, h), manoI=_atras('I', u, c, h))

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .44
def aire_(**k):
    """En el aire: una rodilla al pecho y la otra pata estirada atrás, como en los afiches."""
    return con(**{**dict(cadera=(0, .030, 0), giro=(10, 0, 0), torso=(4, 0, 0), cabeza=(3, 0, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.08, cejaI=.08, sonrie=(1, .7), pieD=pie(.010, .290, .170, 0, 8, 26, 0, 1), pieI=pie(-.030, .120, -.260, 0, -12, 66, 0, 1), gola=.10, colaF=(.20, 0, 0, .45, 0), cola=(10, 0, 0), orejaD=(-10, 0, 0), orejaI=(-10, 0, 0), falda=.6), **k})
A_ESP = dict(Q=(-.600, 1.270, -.060), eje=(-.62, .62, -.48), filo=(-.6, -.7, 0), polo=(1.0, .1, -.4))
def AIRE(**k): return aire_(**{**dict(manoD=mano((.560, .960, .330), (-.35, .70, .62), (.20, -.40, .90), .62, 'T', polo=(1.0, -.4, -.4))), **espada(**A_ESP), **k})
AGACHA = dict(cadera=(0, -.190, -.030), giro=(18, 0, 0), torso=(14, 0, 0), cabeza=(-8, 0, 0), orejaD=(0, 0, 0), orejaI=(0, 0, 0), falda=0, pieD=PZ(.050, .070, 16), pieI=PZ(-.050, -.050, -18), colaF=(0, 0, 0, 0, 0))
ESTIRA = dict(cadera=(0, .060, .020), giro=(3, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 0), falda=.1, pieD=pie(.010, .060, -.020, 0, 8, 52, 0, .6), pieI=pie(-.010, .030, -.120, 0, -8, 58, 0, .6), cola=(-8, 0, 0), orejaD=(4, 0, 0), orejaI=(4, 0, 0))
def salta(A):
    """El juego ya lo está subiendo: se estira entero y enseguida encoge una rodilla. A: cómo va en el aire con lo que lleva."""
    return claves([(0, A(**AGACHA)), (.09, A(**ESTIRA)), (.20, A(**ESTIRA)), (T_SAL, A())])
def p_salto(): return salta(AIRE)
def flota(A, t):
    a = TAU*t/T_AIR; w = math.sin(a); c = math.cos(a); p = A(); mas(p, giro=(1.5*w, 0, 2*c), torso=(0, 3*w, 0), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 10*c, 8*w), orejaD=(3*math.cos(2*a), 0, 0), orejaI=(3*math.cos(2*a), 0, 0), falda=.10*math.sin(2*a)); return p
def p_aire(t): return flota(AIRE, t)
def cae_(A, g, m1, fin, T=T_ATE):
    """Toca con las puntas, dobla hondo y se levanta sin rebotar."""
    return claves([(0, A()), (.045, m1), (.085, g), (.170, g), (.32, fin(cadera=(.012, .004, 0), torso=(2, 4, -2))), (T, fin())])
def p_aterriza():
    """Cae en tres apoyos: las dos patas y una mano en el suelo. No hizo ruido. Está orgulloso."""
    g = con(P0(), cadera=(0, -.400, -.020), giro=(24, 0, 0), torso=(22, 0, -4), cabeza=(-4, 0, 0), pieD=PZ(.130, .140, 28), pieI=PZ(-.130, -.110, -34, talon=16), manoD=palma('D', (.300, .075, .560), (.10, -.10, .98), (0, -1, 0), .10, 'R', polo=(1.0, .2, -.5)), **espada((-.620, .860, -.200), (-.55, .55, -.62), (-.5, -.8, 0), polo=(1.0, .1, -.5)), shu=0, parpadoD=.35, parpadoI=.35, sonrie=(.4, .2), cola=(16, 0, 0)); m1 = con(AIRE(), cadera=(0, -.05, 0), giro=(14, 0, 0), falda=.7, manoD=palma('D', (.420, .520, .480), (.10, -.60, .80), (0, -.8, -.6), .10, 'R', polo=(1.0, 0, -.5)), shu=0); return cae_(AIRE, g, m1, lambda **k: con(P0(), **k) if k else P0())
def fx_aterriza(t, W, pos): return junta(nieve_(t, .070, V(.22, .03, .16), 4, base=0), nieve_(t, .070, V(-.22, .03, -.08), 4, base=4))
def nieve_(t, t0, c, n=4, base=0, dura=.55, r=.36, tam=1.0):
    """Copitos de nieve que levanta al caer: salen para los lados y se posan."""
    d = {}
    for i in range(n):
        u = (t - t0)/(dura*(1 + .12*(i % 3)))
        if 0 < u < 1: a = TAU*(i/n + .13*base); d[f'Copito{base + i}'] = (np.asarray(c, float) + V(math.cos(a)*r*suave(u*1.2), .20*math.sin(math.pi*u)*(1 + .3*(i % 2)), math.sin(a)*r*suave(u*1.2)), ry(3*u + i) @ rx(.5), tam*nace(u, .12, .35)*(1.1 - .15*(i % 3)))
    return d
T_MON = 1.2
def monta_(**k):
    """El cuerpo montado: las patas en V. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.515, -.050), giro=(-4, 0, 0), torso=(6, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.280, .030, .390, 0, 34, -56), pieI=pie(-.280, .030, .390, 0, -34, -56), cola=(2, 0, 0)), **k})
RIENDA = lambda: puño('D', (.140, .880, .480), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5))
def MO(**k): return monta_(**{**dict(manoD=RIENDA(), shu=0), **espada(**AL_HOMBRO), **k})
def trota(M, t): T = T_MON*2; b = aire(t, T/2, .45); s = S_(t, T); p = M(); mas(p, torso=(-2*b, 0, 1.4*s), cabeza=(-1.0*b, 6*s, 1.8*s), respira=1.0*b, parpadoD=.9*parpadeo(t, 1.5), parpadoI=.9*parpadeo(t, 1.5)); mece(p, t, T/2, .8); return p
def p_monta(t): return trota(MO, t)
def galopa(M, t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = M(giro=(9, 0, 0), torso=(14, 0, 0), cabeza=(-2, 0, 0), viento=3.0, **FELIZ); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, .018*h, 0), gola=.08 + .05*h, colaF=(0, 0, 0, .55, 0), cola=(9*math.sin(a + 1), 6*h, 0), lengua=(0, .16*h), orejaD=(-12 + 3*h, 0, 0), orejaI=(-12 + 3*h, 0, 0)); return p
def p_monta_corre(t): return galopa(MO, t)

# ------------------------------------------------------------------------------ con las manos libres: dónde queda el arma de cada clase
CLASE = ['ninja']                                               # con qué arma se están armando los gestos: husky_siberiano_gestos.variantes los rehace para las otras dos
PLANTADO = (1, -.700, .893, .300, 0, 1, 0, -1, 0, .25)                                                                  # el báculo se queda parado solo
HACHAS_P = dict(espL=(1, -.640, .765, .200, .10, -.99, .06, -.35, 0, 1), hacL=(1, .640, .765, .160, -.10, -.99, .06, .35, 0, 1))      # las dos hachas, clavadas en el hielo
def GUARDA(modo='pie'):
    """El Ninja envaina a la espalda (o la deja en el suelo para sentarse); el báculo del Brujo se queda parado; las hachas del Berserker, clavadas."""
    if CLASE[0] == 'brujo': return dict(espL=PLANTADO, shu=0)
    if CLASE[0] == 'berserker': return dict(HACHAS_P, shu=0)
    return dict(enfu=1.0, shu=0) if modo == 'pie' else dict(espL=(1, -.700, .095, .020, .10, 0, 1, 1, 0, -.1), shu=0)

# ------------------------------------------------------------------------------ armarlo todo
OTROS = ('husky_siberiano_pelea', 'husky_siberiano_gestos', 'husky_siberiano_brujo', 'husky_siberiano_berserker')
VARIANTES = lambda n: n.replace('_loop', '').endswith(('_b', '_k')) and n.replace('_loop', '')[:-2] in SOLO_ARMA           # de estos, al juego va solo dónde queda el arma
SOLO_ARMA = set()
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in OTROS:
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    base_ = {}
    try:
        import husky_siberiano_gestos as GE
        for cl, ap in (('brujo', '_b'), ('berserker', '_k')): V_ = GE.variantes(cl, ap); L += V_; base_.update({q[0]: q[0].replace(ap, '') for q in V_}); SOLO_ARMA.update(q[0].replace('_loop', '')[:-2] for q in V_)
    except ModuleNotFoundError as q:
        if 'gestos' not in str(q): raise
    try: import husky_siberiano_despeja as DES
    except ModuleNotFoundError: DES = None
    def T_(n, f, T):
        cl_ = clase_de(n)
        def g(t):
            e.tic, e.dura, e.clase, e.clip = t, T, cl_, n.replace('_loop', ''); p = f(t); return p if DES is None or DES.APAGADO() else DES.aplica(p, DES.en(base_.get(n, n), t), e.viejo)
        g.sola = f; return g
    def crece(f, p):
        """Los efectos se calculan como cuando era chico y de ahí pasan a su cuerpo de ahora: lo que sale de la mano sigue saliendo de la mano."""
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
    """El esqueleto de ahora; los agarres se siguen escribiendo con las medidas del viejo (husky_siberiano_traduce.py)."""
    e = H.esqueleto(m, R); E_.update(e=e.viejo, R=e.viejo.R, m=m, nuevo=e); return e
def preparar(m, R): e = esqueleto(m, R); return e, CL.inercia(m, e, R)
SIGUE = CL.SIGUE; REPOSO = CL.REPOSO; REPOSO.update({'b': 'Idle_b_loop', 'h': 'Guardia_b_loop', 'j': 'Idle_k_loop', 'q': 'Guardia_k_loop'}); CL.clips = clips; CL.esqueleto = esqueleto; CL.preparar = preparar; posar = CL.posar
def _hornea(L):
    """Las telas del Brujo no se calculan en los clips del Berserker, que no las lleva."""
    H.Falda.quieto = H.Capa.quieto = all(n.replace('_loop', '').endswith('_k') or n.replace('_loop', '') in DEL_BERSERKER for n in L); g = CL._G; m, R = g['m'], g['R']; e = esqueleto(m, R); ine = CL.inercia(m, e, R); base = g['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in L:                                                                                                         # lo mismo que el de todos, con sus dos esqueletos
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); CL._FI.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, g['escala'], sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if SIGUE.get(n) in g['faltan']: n2 = SIGUE[n]; _, T2, f2, fx2, fps2, _ = T_[n2]; m.clips.clear(); q = hornear(m, e, ine, n2, T2, f2, fps2, fx2, g['escala'], sigue=True, calienta=T2*2); out.append((n2, T2, q, fps2))
    return out
def _guardados(L, reparte):
    """HS_BASES=carpeta: para probar rápido, los reposos se guardan y no se vuelven a calcular mientras no cambien el esqueleto ni este archivo."""
    import os, pickle, hashlib; d = os.environ.get('HS_BASES')
    if not d: return reparte(L)
    a = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(b''.join(open(os.path.join(a, q), 'rb').read() for q in ('husky_siberiano_clips.py', 'husky_siberiano_huesos.py', 'husky_siberiano_vivo.py', 'husky_siberiano_traduce.py', 'husky_siberiano_brujo.py', 'husky_siberiano_berserker.py') if os.path.exists(os.path.join(a, q)))).hexdigest()[:10]; f = os.path.join(d, f'bases_{h}.pkl')
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = reparte(L); pickle.dump(r, open(f + '.tmp', 'wb')); os.replace(f + '.tmp', f); return r
def clase_de(n): n = n.replace('_loop', ''); return 'brujo' if n.endswith('_b') or n in DEL_BRUJO else 'berserker' if n.endswith('_k') or n in DEL_BERSERKER else 'ninja'
DEL_BRUJO = {'Canta', 'Orbe', 'Garras', 'Rayo', 'Vacio', 'Eclipse', 'Pulgas', 'Mirada', 'Mal_ojo', 'Plaga', 'Ancestral', 'Hueso', 'Sello', 'Guardian', 'Aullido', 'Manada', 'Cuenta_secretos', 'Cuaderno_g'}
DEL_BERSERKER = set()                                           # sus habilidades: las anota husky_siberiano_berserker.py
def animar(m, R, escala, solo=None, procesos=4):
    """Lo mismo que hace el de todos, repartido en más procesos. solo: nada más que esos clips (y los reposos, de donde salen todos)."""
    from multiprocessing import get_context
    g = CL._G; e = esqueleto(m, R); todos = [(q[0], q[1]) for q in clips(e, R)]; hay = {n for n, _ in todos}; BA = [n for n in REPOSO.values() if n in hay]; falta = [(n, T) for n, T in todos if solo is None or n.replace('_loop', '') in solo or n in BA]; g.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta})
    def reparte(L):
        with get_context('fork').Pool(procesos) as po: return {n: (T, z, fps) for h in po.imap_unordered(_hornea, [[n] for n, T in sorted(L, key=lambda q: -q[1])]) for n, T, z, fps in h}
    R0 = _guardados([q for q in falta if q[0] in BA], reparte); ine = CL.inercia(m, e, R)
    for a, n in REPOSO.items():
        if n in R0: g['base'][a] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in R0[n][1][0].items() if k in ine.sueltas}
    m.clips.clear(); H_ = reparte([(n, T) for n, T in falta if n not in BA and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in g['faltan'])]); H_.update(R0)
    for n, T in falta: T, z, fps = H_[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e
