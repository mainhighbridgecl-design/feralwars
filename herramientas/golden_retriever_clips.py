"""Animaciones del Golden Retriever jugable: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en golden_retriever_huesos.py;
los golpes y las habilidades del Chamán, en golden_retriever_pelea.py; lo que siente y hace cuando nadie lo mira, en golden_retriever_gestos.py; lo del Guardián y lo del
Rastreador, en golden_retriever_guardian.py y golden_retriever_rastreador.py.

Quién es: todo lo que se pierde, él lo trae de vuelta. Siempre contento, con la lengua afuera y la cola que no para; si algo le llama la atención, ladea la cabeza. Su bastón
es el primer palo que le tiraron, y lo cuida: al caminar se apoya en él, al correr lo lleva parejo con el suelo para no golpearlo, y para tener las manos libres lo planta.
Es liviano para su tamaño: todo le rebota, y la cola le mueve las caderas.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (el bastón plantado), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia_libre; y los de las otras clases, 'g' =
Guardia_g, 'i' = Idle_r, 'r' = Guardia_r y 'p' = Guardia_p. Los nombres sin apellido son los del juego; con «_g», «_r» y «_p» van los mismos con la lanza y el escudo, con la
escopeta y con las pistolas: el juego los pone en lugar de los de siempre (personaje_vivo.gd).
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
import golden_retriever_huesos as H
from golden_retriever_huesos import *
from golden_retriever_copias import copia
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido
CL = copia('maine_coon_clips', maine_coon_huesos=H)
E_, _FI, mm, espada, dos, palma, puño, en_cab, en_hoja, palma_c, junta, fijo, nace, espejo_ = (getattr(CL, n) for n in ('E_', '_FI', 'mm', 'espada', 'dos', 'palma', 'puño', 'en_cab', 'en_hoja', 'palma_c', 'junta', 'fijo', 'nace', 'espejo_'))
CL.HOM = {'D': V(.392, 1.292, 0), 'I': V(-.392, 1.292, 0)}

# ------------------------------------------------------------------------------ el escudo se pide por donde tiene que quedar, y la mano lo busca
def _log(R):
    c = max(-1.0, min(1.0, (float(np.trace(R)) - 1)/2)); a = math.acos(c); v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); return v*.5 if a < 1e-4 else v*(a/(2*math.sin(max(1e-6, a))))
def escudo(c, N, U=(0, 1, 0), d=None, polo=(1.0, -.15, -.45), w='R'):
    """La tabla en el brazo izquierdo: su centro en c, mirando hacia N, con lo alto hacia U. La mano toma el asa del medio con el pulgar hacia arriba; d, si hace falta torcerla."""
    e = E_['e']; G0, S0, U0, N0, c0 = e.puerta; N = uni(np.array(N, float)); U = np.array(U, float); U = uni(U - N*np.dot(U, N)); S = cruz(U, N); D = np.stack([S, U, N], 1); Q = np.array(c, float) + D @ e.R.ASA
    d = uni(np.array(d, float)) if d is not None else -S; n = d*np.dot(N, d) - N; n = uni(n) if np.linalg.norm(n) > .18 else uni(d*np.dot(U, d) - U); a = cruz(n, d); RM = M_(a, cruz(d, a)) @ e.ma['D']['M'].T
    Q = Q - N*H.HOLGURA*(1 - float(np.dot(d, N))**2)                                                                    # el dorso de la mano no atraviesa las tablas (golden_retriever_huesos.py)
    return dict(manoD=mano(Q - RM @ e.agarre['D'], a, d, 1.0, w, polo), asa=_log(RM.T @ D @ np.stack([S0, U0, N0], 1).T))
def plantada(c, N, U=(0, 1, 0), k=1): return (k, *c, *N, *U)                                                            # el escudo clavado en el suelo, con el centro en c
def en_escudo(P, x, y, z=0.0):
    """Un punto del escudo plantado P: x a lo ancho, y a lo alto, z hacia donde mira."""
    c, N, U = (np.asarray(P[i:i + 3], float) for i in (1, 4, 7)); N = uni(N); U = uni(U - N*np.dot(U, N)); return c + cruz(U, N)*x + U*y + N*z

# ------------------------------------------------------------------------------ los reposos
Q_B, A_B = V(-.765, .918, .300), uni(V(-.035, 1, .020))                                                                 # el bastón plantado a su derecha: la punta justo en el suelo
BAS = (1, *Q_B, *A_B, .34, 0, 1)
PTA = plantada((1.070, .700, -.020), (.46, .03, .88), (-.06, 1, -.06))                                                   # y la tabla, clavada en la arena a su izquierda (solo la lleva el Guardián)
def EN_BASTON(y=0.0, **k): return puño('I', tuple(Q_B + A_B*y), tuple(A_B), k.get('d', (.35, .05, .95)), 'R', polo=k.get('polo', (.9, -.55, -.5)))
SUELTA_D, SUELTA = mano((.632, .770, .120), (-.30, .20, .93), (.12, -.98, .14), .32, 'T', polo=(1.0, -.2, -.7)), mano((-.632, .770, .120), (.30, .20, .93), (-.12, -.98, .14), .32, 'T', polo=(1.0, -.2, -.7))
BASE = dict(cadera=(.008, -.022, 0), giro=(1, 0, 0), torso=(1, 0, 0), cabeza=(-3, 0, 2), boca=13, lengua=(.62, .55), sonrie=(.85, .85), parpadoD=.05, parpadoI=.05, cejaD=.03, cejaI=.03, cenoD=-3, cenoI=-3, pieD=pie(.030, 0, .040, 0, 15), pieI=pie(-.030, 0, -.020, 0, -20), manoD=SUELTA_D, manoI=mano((-.72, .90, .18), (.18, .10, .98), (.10, -.98, .14), .9), espL=BAS, pta=PTA, **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'lengua', 'espL', 'pta')})
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI')); CL.con, CL.mas, CL.claves = con, mas, claves
def QUI(p=None, **k):
    """La postura de reposo con la mano ya en el bastón (hace falta el esqueleto para calcularla)."""
    q = con(p); q['manoI'][:] = EN_BASTON(); return con(q, **k)
SIN_PTA, SIN_BAS = (0, *PTA[1:]), (0, *BAS[1:])
SERIO = dict(boca=0, lengua=(0, 0), sonrie=(.15, .15), cenoD=20, cenoI=20, cejaD=-.08, cejaI=-.08, parpadoD=.26, parpadoI=.26)      # cuando va en serio
FELIZ = dict(boca=20, lengua=(.9, .75), sonrie=(1, 1), cejaD=.09, cejaI=.09, cenoD=-5, cenoI=-5)
def menea(p, t, k=1.0, hz=3.0, am=30, cuerpo=4.0):
    """La cola a todo lo que da: primero ella, y si está muy contento, le mueve hasta las caderas."""
    w = math.sin(TAU*t*hz); p['cola'][1] += am*k*w; p['cola'][2] += .35*am*k*math.sin(TAU*t*hz - .9); p['giro'][1] += cuerpo*k*math.sin(TAU*t*hz + .6); p['cadera'][0] += .006*cuerpo*k*w; p['torso'][1] -= .8*cuerpo*k*math.sin(TAU*t*hz + .6)
def jadea(p, t, k=1.0, hz=3.4):
    """El jadeo de perro contento: la boca, la lengua y el pecho a la vez."""
    w = math.sin(TAU*t*hz); mas(p, boca=2.6*k*w, lengua=(.10*k*w, .16*k*math.sin(TAU*t*hz - .8)), torso=(-.7*k*w, 0, 0), respira=.7*k*w)

T_IDLE = 6.0
def p_idle(t):
    """Jadea contento, la cola no para y mira a todos lados: por si alguien perdió algo. De pronto oye un ruido: cierra la boca, ladea la cabeza… no era nada, y sigue feliz."""
    T = T_IDLE; b = aire(t, T/3, .45); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .62, 2.30, 5.35); k = tramo(t, 2.75, 4.35, .10, .16); p = QUI(); j = 1 - k
    gi = curva([(0, 0), (.45, 0), (1.05, -20), (2.05, -22), (2.70, 4), (2.90, 20), (4.30, 21), (4.80, 4), (6.0, 0)], t); ml = curva([(0, 0), (.70, 0), (.95, -8), (2.0, -4), (2.75, 9), (3.3, 6), (4.4, 2), (6.0, 0)], t)
    mas(p, cadera=(.007*s, .012*b - .004, 0), giro=(0, .7*s, -.5*s), torso=(-2.0*b + .8, gi*.15, .6*s), cabeza=(-1.0*b + 2*k, gi, 1.6*s2 + 17*k), respira=1.2*b - .2, mirada=(ml, 1.2*math.sin(TAU*t/T*2 + 1) + 5*k), parpadoD=.95*par, parpadoI=.95*par, cejaD=.10*k, cejaI=.02*k, cenoD=-3*k,
        boca=-13*k, lengua=(-.62*k, -.55*k), sonrie=(-.45*k, -.45*k), manoD=mm(.004*s, .006*b, .006*s), manoI=mm(0, .004*b, 0), gola=.03*b, orejaD=(0, -13*k + 9*campana(t, 1.5, .13), 0), orejaI=(0, -10*k + 9*campana(t, 5.0, .13), 0), nariz=-2.5*campana(t, 3.4, .16) - 2.5*campana(t, 3.75, .14))
    jadea(p, t, j); menea(p, t, 1 - .82*k, 2.0, 24, 2.0); mas(p, cola=(3*b + 9*k, 0, 0)); return p

T_GUA = 1.50
G_BAS = dict(Q=(-.500, 1.060, .470), eje=(-.16, .97, .17), filo=(.25, 0, 1))
def GU(**k):
    """En guardia: el bastón adelante, la palma izquierda abierta que ya le brilla, y por una vez la boca cerrada. Con sus amigos no se juega."""
    return con(**{**dict(cadera=(0, -.095, -.015), giro=(4, -20, 0), torso=(7, -4, 0), cabeza=(1, 3, -2), pieD=pie(.050, 0, .200, 0, 12), pieI=pie(-.075, 0, -.185, 6, -36), gola=.10, cola=(10, 0, 0), espL=SIN_BAS, pta=SIN_PTA, manoD=palma('D', (.600, 1.080, .560), (.18, .86, .48), (-.35, .10, .93), .16, 'R', polo=(1.0, -.6, -.3)), **SERIO), **espada(**G_BAS, polo=(1.0, -.35, -.55)), **k})
def p_guardia(t):
    """Rebota en las patas, el bastón le baila en la mano y la cola lo delata igual: va lenta, pero va."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.012*w, -.024*b, .008*w), giro=(0, 1.8*w, 0), torso=(1.6*b, 0, .8*w), cabeza=(-1.4*b, -1.8*w, 1.0*w), respira=1.2*b, gola=.05*b, cola=(3*b, 13*w, 6*math.sin(a - .8)), parpadoD=.70*campana(t, 1.05, .08), parpadoI=.70*campana(t, 1.05, .08), manoD=mm(.010*w, .016*b, .012*w), manoI=(.008*w, .014*b, .006*w, .03*w, 0, .03*w, *[0]*11)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: los mismos reposos con las manos libres
NADA_ = dict(espL=SIN_BAS, pta=SIN_PTA, desliza=0, rueda=0, asa=(0, 0, 0), dosm=(0, -.115, 0, 0, 1), esco=1.0, pis=(1, 1))      # no lleva nada
def _patitas(): return dict(manoD=palma('D', (.205, 1.020, .500), (-.10, -.70, .70), (0, -.72, -.70), .40, 'T', polo=(1.0, -.9, -.3)), manoI=palma('I', (-.205, 1.020, .500), (.10, -.70, .70), (0, -.72, -.70), .40, 'T', polo=(1.0, -.9, -.3)))
def LIB(**k): return con(**{**NADA_, **_patitas(), **dict(torso=(-2, 0, 0)), **k})
def _libre(p, **k):
    for a, v in {**NADA_, **k}.items(): p[a][:] = v
    return p
def p_libre(t):
    """Con las manos vacías, las junta adelante, como quien espera que le tiren la pelota."""
    p = p_idle(t); b = aire(t, T_IDLE/3, .45); s = seno(t, T_IDLE); q = _patitas(); _libre(p, **q); w = math.sin(TAU*t*2.0); mas(p, torso=(-2, 0, 0), manoD=mm(.003*s, .010*b + .006*w, .004*s), manoI=mm(.003*s, .010*b - .006*w, -.004*s)); return p
PU_D, PU_I = ((.290, 1.120, .560), (-.25, .55, -.80), (-.20, .80, .52)), ((-.320, 1.170, .400), (.30, .60, -.74), (.15, .78, .60))
def GL(**k):
    """En guardia sin arma: las manos arriba, listo para saltar para cualquier lado."""
    return con(GU(), **{**NADA_, **dict(manoD=puño('D', *PU_D, polo=(1.0, -.7, -.2)), manoI=puño('I', *PU_I, polo=(1.0, -.7, -.2))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', *NADA_): p[k] = q[k]
    mas(p, manoD=mm(.012*w, .020*b, .020*w), manoI=mm(.010*w, .024*(1 - b), -.020*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .84, .320                                                                                                # 1,0 bloque por segundo, sin contar su porte
T_COR, A_COR = .54, .358                                                                                                # y 3,0
def _pasos(p, u, A, alto, apoyo, talon, puntas, x, gi, lanza): p['pieD'][:] = pie_ciclo(u, A, alto, apoyo, talon, puntas, x, gi, lanza); p['pieI'][:] = pie_ciclo(u + .5, A, alto, apoyo, talon, puntas, -x, -gi, lanza)
def camina(t, **k):
    """El cuerpo al caminar, sin los brazos: un trotecito alegre, con rebote, la cabeza en alto y la cola que saluda."""
    T = T_CAM; u = t/T; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); p = con(**{**dict(cadera=(0, -.036, 0), giro=(2, 0, 0), torso=(0, 0, 0), cabeza=(-3, 0, 0), espL=SIN_BAS, pta=SIN_PTA), **k}); _pasos(p, u, A_CAM, .125, .60, 26, 0, .010, 8, 12)
    mas(p, cadera=(.030*st, .032*h, 0), giro=(0, -7*c, 3.6*st), torso=(1.0*h, 11*c, -5.2*st), cabeza=(-1.4*h, 0, 3.0*st), respira=.6*h, gola=.03*h, cola=(9 + 6*h, 0, 0), viento=.5, orejaD=(0, -7*h, 0), orejaI=(0, -7*h, 0), parpadoD=.8*campana(t, .50, .07), parpadoI=.8*campana(t, .50, .07)); jadea(p, t, .8, 2/T); menea(p, t, .8, 1/T, 30, 0); return p, u, c, h, st
def p_caminar(t):
    """El bastón le hace de tercera pata: lo planta junto con la pata izquierda, se apoya y lo adelanta."""
    p, u, c, h, st = camina(t); v = (u + .02) % 1.0; ap = .56
    if v < ap: z, y = mz(A_CAM*.80, -A_CAM*.80, v/ap), 0.0
    else: q = (v - ap)/(1 - ap); z, y = mz(-A_CAM*.80, A_CAM*.80, suave(q)), .150*math.sin(math.pi*q)
    pu = V(-.800, .012 + y, .330 + z); ma = V(-.715, 0, .300 + z*.34); ej = uni(V(ma[0] - pu[0], math.sqrt(max(.01, .902**2 - (ma[0] - pu[0])**2 - (ma[2] - pu[2])**2)), ma[2] - pu[2])); Q = pu + ej*.902; mas(p, giro=(0, 0, 0)); m_ = espada(tuple(Q), tuple(ej), (.3, 0, 1), d=(.30, -.10, .95), polo=(1.0, -.45, -.75))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _brazo(.5 - .44*c); return p
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso, con la mano suelta: k = 0 atrás, 1 adelante."""
    c = mz(V(.585 + abre, .850, -.200), V(.400, 1.010, .500), k); a = mz(V(-.20, .55, .80), V(-.35, .62, -.70), k); d = mz(V(-.05, -.75, .66), V(-.30, .62, .72), k); return puño('D', c, a, d, 'T', polo=(.80, -.30, -1.0))
def p_caminar_libre(t): p, u, c, h, st = camina(t); return _libre(p, manoD=_brazo(.5 - .44*c), manoI=espejo_(_brazo(.5 + .44*c)))
def corre(t, **k):
    """El cuerpo al correr: zancadas largas, la lengua que flamea, las orejas al viento… que le aletean como si fuera a despegar."""
    T = T_COR; u = t/T; a = TAU*u; c = math.cos(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(**{**dict(cadera=(0, -.065, -.010), giro=(11, 0, 0), torso=(7, 0, 0), cabeza=(-1, 0, 0), boca=20, lengua=(.95, .30), sonrie=(1, 1), parpadoD=.0, parpadoI=.0, cejaD=.06, cejaI=.06, espL=SIN_BAS, pta=SIN_PTA, voltea=1.0), **k}); _pasos(p, u, A_COR, .30, .34, 38, 4, .012, 5, 30)
    mas(p, cadera=(.018*st, .058*h, 0), giro=(1.6*h, -10*c, 3.4*st), torso=(-3.0*h, 18*c, -4.6*st), cabeza=(1.5*h, 0, 1.6*st), respira=.5 + .5*h, boca=4*h, lengua=(.06*h, .22*h), gola=.05 + .05*h, colaF=(0, 0, 0, .70), cola=(8 + 6*math.sin(2*a + 1.2), 9*math.sin(a + 1.0), 7*math.sin(a - .4)), viento=1.15, tela=(.30, 46), orejaI=(34 + 8*h, -54 - 14*h, 0), orejaD=(6*h, -10*h, 0), nariz=1.0*h); return p, u, c, h, st
def p_correr(t):
    """Lleva el bastón parejo con el suelo, como el que por fin trae de vuelta el palo."""
    p, u, c, h, st = corre(t); m_ = espada((-.660, .860 + .030*h, .020 - .090*c), (-.10, .10 + .10*math.sin(TAU*u - .3), .99), (.5, 1, 0), d=(.10, -.80, .30), polo=(1.0, -.20, -.80))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _brazo(.5 - .60*c, .02); return p
def p_correr_libre(t): p, u, c, h, st = corre(t); return _libre(p, manoD=_brazo(.5 - .62*c, .02), manoI=espejo_(_brazo(.5 + .62*c, .02)))

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .44
def aire_(**k):
    """El cuerpo en el aire: las patas encogidas, las orejas de alas y una alegría enorme. Saltar es lo mejor que hay."""
    return con(**{**dict(cadera=(0, .030, 0), giro=(6, 0, 0), torso=(3, 0, 0), cabeza=(2, 0, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.12, cejaI=.12, cenoD=-6, cenoI=-6, sonrie=(1, 1), boca=24, lengua=(.8, .1), pieD=pie(.035, .235, .180, 0, 12, 20, 0, 1), pieI=pie(-.035, .115, -.130, 0, -12, 46, 0, 1), gola=.10, colaF=(.45, 0, 0, .25), cola=(12, 0, 0), orejaD=(0, -46, 0), orejaI=(0, -46, 0), falda=.5, espL=SIN_BAS, pta=SIN_PTA), **k})
A_BAS = dict(Q=(-.680, 1.330, .230), eje=(-.46, .86, .20), filo=(.6, 0, .8))
def AIRE(**k): return aire_(**{**dict(manoD=palma('D', (.800, 1.420, .180), (.74, .62, .20), (.10, -.45, .88), .12, 'T', polo=(1.0, -.3, -.4))), **espada(**A_BAS, polo=(1.0, -.3, -.4)), **k})
AGACHA = dict(cadera=(0, -.165, -.020), giro=(16, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), orejaD=(0, 0, 0), orejaI=(0, 0, 0), falda=0, pieD=pie(.050, 0, .060, 0, 16), pieI=pie(-.050, 0, -.050, 0, -18), colaF=(0, 0, 0, 0))
ESTIRA = dict(cadera=(0, .060, .020), giro=(3, 0, 0), torso=(-7, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.020, .060, -.020, 0, 12, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -12, 56, 0, .6), cola=(-8, 0, 0), orejaD=(0, 10, 0), orejaI=(0, 10, 0))
def salta(A):
    """El juego ya lo está subiendo: se estira entero y enseguida encoge las patas. A: cómo va en el aire con lo que lleva."""
    return claves([(0, A(**AGACHA)), (.09, A(**ESTIRA)), (.20, A(**ESTIRA)), (T_SAL, A())])
def p_salto(): return salta(AIRE)
def flota(A, t):
    a = TAU*t/T_AIR; w = math.sin(a); p = A(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 14*math.cos(a), 0), orejaD=(0, 9*math.cos(2*a), 0), orejaI=(0, 9*math.cos(2*a), 0), lengua=(0, .10*math.cos(2*a))); return p
def p_aire(t): return flota(AIRE, t)
def p_aterriza():
    """Cae blandito, planta el bastón y le queda la lengua rebotando."""
    g = QUI(cadera=(.008, -.250, -.040), giro=(19, 0, 0), torso=(17, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.060, 0, .060, 0, 22), pieI=pie(-.060, 0, -.050, 0, -26), parpadoD=.55, parpadoI=.55, boca=10, lengua=(.6, .9), manoD=palma('D', (.700, .930, .280), (.60, -.25, .75), (0, -1, .1), .1, 'R'), cola=(18, 0, 0), orejaD=(0, 14, 0), orejaI=(0, 14, 0)); g['manoI'][:] = EN_BASTON(.05); m1 = con(AIRE(), cadera=(0, -.03, 0), giro=(9, 0, 0), falda=0, **espada((-.740, 1.040, .360), (-.16, .96, .10), (.3, 0, 1), polo=(1.0, -.3, -.5)))
    return claves([(0, AIRE()), (.045, m1), (.085, g), (.140, g), (.30, QUI(cadera=(.008, .020, 0), torso=(-5, 0, 0))), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .070, V(.22, .04, .14), 3, .55, .32, base=0, abre=.45), polvo(t, .070, V(-.22, .04, -.06), 3, .55, .32, base=3, abre=.45))
T_MON = 1.2
def monta_(**k):
    """El cuerpo montado: las patas en V. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.520, -.050), giro=(-7, 0, 0), torso=(8, 0, 0), cabeza=(-3, 0, 1), pieD=pie(.300, .030, .400, 0, 38, -58), pieI=pie(-.300, .030, .400, 0, -38, -58), colaF=(.35, 0, 0, 0), cola=(4, 0, 0), espL=SIN_BAS, pta=SIN_PTA), **k})
def MO(**k): return monta_(**{**dict(manoD=puño('D', (.170, .930, .520), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5))), **espada((-.560, .960, .430), (-.30, .94, .10), (.6, 0, .8), w='T', polo=(1.0, -.6, -.5)), **k})
def trota(M, t): T = T_MON*2; b = aire(t, T/2, .45); s = seno(t, T); p = M(); mas(p, torso=(-2*b, 0, 1.0*s), cabeza=(-1.0*b, 7*s, 1.4*s), respira=1.0*b, parpadoD=.9*parpadeo(t, 1.5), parpadoI=.9*parpadeo(t, 1.5)); jadea(p, t, .8, 7/T); menea(p, t, .8, 5/T, 24, 0); return p
def p_monta(t): return trota(MO, t)
def galopa(M, t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = M(giro=(8, 0, 0), torso=(11, 0, 0), cabeza=(-2, 0, 0), boca=22, lengua=(.95, .3), sonrie=(1, 1), cejaD=.08, cejaI=.08, viento=3.2, voltea=1.0, orejaI=(34, -56, 0)); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, .018*h, 0), manoI=(0, .02*h, 0, 0, .05*h, .05*h, *[0]*11), gola=.08 + .05*h, cola=(9*math.sin(a + 1), 8*h, 0), lengua=(0, .20*h), orejaI=(0, 10*h, 0)); return p
def p_monta_corre(t): return galopa(MO, t)


# ------------------------------------------------------------------------------ armarlo todo
OTROS = ('golden_retriever_pelea', 'golden_retriever_gestos', 'golden_retriever_guardian', 'golden_retriever_rastreador')
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in OTROS:
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    try: import golden_retriever_despeja as DES
    except ModuleNotFoundError: DES = None
    def T_(n, f, T):
        def g(t):
            e.tic, e.dura = t, T; p = f(t); return p if DES is None or DES.APAGADO() else DES.aplica(p, DES.en(n, t), e)
        g.sola = f; return g
    def corta(f, T, si):
        """Los efectos se apagan antes de que termine la animación: nada queda en el aire."""
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, g_, np.asarray(s, float)*k) for n, (x, g_, s) in d.items()}
        return g
    return [(n, T, T_(n, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L]
SIGUE = CL.SIGUE; REPOSO = CL.REPOSO; REPOSO.update({'g': 'Guardia_g_loop', 'i': 'Idle_r_loop', 'r': 'Guardia_r_loop', 'p': 'Guardia_p_loop'}); CL.clips = clips; animar, posar, preparar = CL.animar, CL.posar, CL.preparar
