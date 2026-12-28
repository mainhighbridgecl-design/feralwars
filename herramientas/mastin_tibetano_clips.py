"""Animaciones del Mastín tibetano jugable: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en mastin_tibetano_huesos.py;
los golpes y las habilidades, en mastin_tibetano_pelea.py; lo que siente y hace cuando nadie lo mira, en mastin_tibetano_gestos.py.

Quién es: se cree una montaña, y las montañas no se mueven. Donde se para, planta su puerta: hay casa. Por eso quieto no lleva las armas en la mano: la puerta queda
clavada en el suelo con su brazo encima y la maza de pie, como un bastón. La cara no se le mueve; la cola lo delata.
Todo lo suyo pesa: arranca de la cadera, tarda en llegar y se queda.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (la puerta plantada), 'G' = Guardia (la puerta por delante, la maza atrás), 'L' = Libre (sin arma) y 'K' = Guardia_libre.
Los nombres y los tiempos son los del Maine Coon, porque los pone el juego. Las herramientas (hornear en dos procesos, pedir la mano por donde tiene que quedar el
arma) son las suyas, en copia privada.
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
import mastin_tibetano_huesos as H
from mastin_tibetano_huesos import *
from mastin_tibetano_copias import copia
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido
CL = copia('maine_coon_clips', maine_coon_huesos=H)
E_, _FI, mm, espada, dos, palma, puño, en_cab, en_hoja, palma_c, junta, fijo, nace, espejo_ = (getattr(CL, n) for n in ('E_', '_FI', 'mm', 'espada', 'dos', 'palma', 'puño', 'en_cab', 'en_hoja', 'palma_c', 'junta', 'fijo', 'nace', 'espejo_'))
CL.HOM = {'D': V(.462, 1.345, 0), 'I': V(-.462, 1.345, 0)}

# ------------------------------------------------------------------------------ la puerta se pide por donde tiene que quedar, y la mano la busca
def _log(R):
    c = max(-1.0, min(1.0, (float(np.trace(R)) - 1)/2)); a = math.acos(c); v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); return v*.5 if a < 1e-4 else v*(a/(2*math.sin(max(1e-6, a))))
def escudo(c, N, U=(0, 1, 0), d=None, polo=(1.0, -.15, -.55), w='R'):
    """La puerta en el brazo izquierdo: su centro en c, mirando hacia N, con lo alto hacia U. d: hacia dónde siguen los dedos (si no se dice, como venga el antebrazo).
    El dorso de la mano va contra las tablas, como en un escudo con correas."""
    e = E_['e']; G0, S0, U0, N0, c0 = e.puerta; N = uni(np.array(N, float)); U = np.array(U, float); U = uni(U - N*np.dot(U, N)); D = np.stack([cruz(U, N), U, N], 1); Q = np.array(c, float) + D @ e.R.ASA
    d = np.array(d, float) if d is not None else Q - (CL.HOM['D'] + V(.26, -.26, -.06)); d = uni(d); n = d*np.dot(N, d) - N; n = uni(n) if np.linalg.norm(n) > .18 else uni(d*np.dot(U, d) - U); a = cruz(n, d); RM = M_(a, cruz(d, a)) @ e.ma['D']['M'].T
    return dict(manoD=mano(Q - RM @ e.agarre['D'], a, d, 1.0, w, polo), asa=_log(RM.T @ D @ np.stack([S0, U0, N0], 1).T))
def plantada(c, N, U=(0, 1, 0), k=1): return (k, *c, *N, *U)                                                            # la puerta clavada en el suelo, con el centro en c
def en_puerta(P, x, y, z=0.0):
    """Un punto de la puerta plantada P: x a lo ancho, y a lo alto, z hacia donde mira."""
    c, N, U = (np.asarray(P[i:i + 3], float) for i in (1, 4, 7)); N = uni(N); U = uni(U - N*np.dot(U, N)); return c + cruz(U, N)*x + U*y + N*z

# ------------------------------------------------------------------------------ los reposos
PTA = plantada((1.000, .764, .360), (.24, .015, .97), (-.02, 1, -.02))                                                   # adelante y a su izquierda
MAZ = (1, -.835, .838, .330, .045, -1, -.03, .55, 0, .83)                                                               # la maza parada sobre la cabeza
SOBRE = mano(tuple(en_puerta(PTA, -.215, .812, -.168)), (-.90, .16, .12), (.10, -.30, .95), .34, 'R', polo=(1.0, -.10, -.55))          # el brazo apoyado en el canto de arriba
def EN_BASTON(y=.805, **k): return puño('I', (-.8335, y, .331), (.045, 1, -.05), (.62, -.10, .78), 'R', polo=k.get('polo', (1.0, -.25, -.65)))
BASE = dict(cadera=(.020, -.046, 0), giro=(-2, 0, 1), torso=(-4, -3, 0), cabeza=(-2, 0, 1), parpadoD=.24, parpadoI=.24, cejaD=0, cejaI=0, cenoD=4, cenoI=4, sonrie=(.10, .10), pieD=pie(.085, 0, .070, 0, 14), pieI=pie(-.100, 0, -.030, 0, -28), manoD=SOBRE, manoI=mano((-.80, .83, .14), (.18, .10, .98), (.10, -.98, .14), .9), espL=MAZ, pta=PTA, **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'espL', 'pta')})
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI')); CL.con, CL.mas, CL.claves = con, mas, claves
def QUI(p=None, **k):
    """La postura de reposo con la mano ya en el bastón (hace falta el esqueleto para calcularla)."""
    q = con(p); q['manoI'][:] = EN_BASTON(); return con(q, **k)
SIN_PTA = (0, *PTA[1:]); SIN_MAZ = (0, *MAZ[1:])

T_IDLE = 6.0
def p_idle(t):
    """La montaña: respira hondo, mira despacio a un lado y al otro, le tiembla una oreja. De pronto huele algo rico y la cola se le va sola; la cara, nada."""
    T = T_IDLE; b = aire(t, T/2, .45); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .70, 2.70, 5.10); k = tramo(t, 3.30, 4.90, .20, .30); p = QUI()
    gi = curva([(0, 0), (.70, 0), (1.45, -20), (2.45, -21), (3.15, 7), (4.6, 9), (5.40, 2), (6.0, 0)], t); ml = curva([(0, 0), (.95, 0), (1.20, -8), (2.4, -5), (2.75, 8), (3.4, 4), (4.6, 0), (6.0, 0)], t)
    mas(p, cadera=(.008*s, .012*b - .004, 0), giro=(0, .8*s, -.6*s), torso=(-2.8*b + 1.0, gi*.14, .7*s), cabeza=(-1.2*b - 5*k, gi, 1.4*s2 + 2*k), respira=1.7*b - .25, mirada=(ml, 1.2*math.sin(TAU*t/T*2 + 1) + 4*k), parpadoD=.76*par + .10*k, parpadoI=.76*par + .10*k, olfatea=.9*k, vuela=t*2.0, sonrie=(.35*k, .35*k), cejaD=.05*k, cejaI=.05*k,
        manoD=mm(0, .003*b, 0), manoI=mm(0, .003*b, 0), gola=.035*b, orejaD=(6*campana(t, 1.62, .13), -9*campana(t, 1.62, .13), 0), orejaI=(7*campana(t, 5.35, .13), -10*campana(t, 5.35, .13), 0), cola=(2 + 3*b + 6*k, 6*s + 20*k*math.sin(TAU*(t - 3.3)*2.5), 0), nariz=-2.0*campana(t, 2.0, .2)); return p

T_GUA = 1.60
G_PTA = dict(c=(.765, .895, .610), N=(.42, .02, .91), U=(.04, 1, -.04)); G_MAZ = dict(Q=(-.640, 1.215, .085), eje=(-.36, .86, -.36), filo=(.7, 0, .7))
def GU(**k):
    """En guardia: detrás de la puerta, el hombro izquierdo adelante, y la maza cargada atrás. Solo se le ven los ojos."""
    return con(**{**dict(cadera=(-.010, -.130, -.020), giro=(5, -26, 0), torso=(10, -6, 0), cabeza=(2, 2, -2), parpadoD=.32, parpadoI=.32, cenoD=11, cenoI=11, cejaD=-.02, cejaI=-.02, sonrie=(0, 0), grune=(.20, .30), pieD=pie(.060, 0, .245, 0, 10), pieI=pie(-.105, 0, -.225, 7, -40), gola=.14, cola=(8, 0, 0), orejaD=(8, -4, 0), orejaI=(8, -4, 0), espL=SIN_MAZ, pta=SIN_PTA), **escudo(**G_PTA), **espada(**G_MAZ, polo=(1.0, -.05, -.65)), **k})
def p_guardia(t):
    """Rebota apenas en las rodillas, la maza se balancea detrás del hombro y asoma la mirada por encima del canto."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.012*w, -.024*b, .008*w), giro=(0, 1.8*w, 0), torso=(1.6*b, 0, .8*w), cabeza=(-1.4*b, -1.8*w, 1.0*w), respira=1.3*b, gola=.05*b, cola=(3*b, 9*w, 0), parpadoD=.50*campana(t, 1.10, .08), parpadoI=.50*campana(t, 1.10, .08), manoD=mm(.006*w, .012*b, .006*w), manoI=(.012*w, .020*b, -.012*w, .04*w, 0, .05*w, *[0]*11)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: los mismos reposos con las manos libres
T_LIB = 6.0
CIN_D, CIN_I = mano((.545, .925, .130), (.10, .55, -.80), (-.80, -.42, .40), .92, 'T', polo=(1.0, .05, -.55)), mano((-.545, .925, .130), (-.10, .55, -.80), (.80, -.42, .40), .92, 'T', polo=(1.0, .05, -.55))
SUELTA_D, SUELTA = mano((.700, .815, .110), (-.24, .10, .96), (.10, -.98, .14), .40, 'T', polo=(1.0, -.1, -.7)), mano((-.700, .815, .110), (.24, .10, .96), (-.10, -.98, .14), .40, 'T', polo=(1.0, -.1, -.7))
NADA_ = dict(espL=SIN_MAZ, pta=SIN_PTA, desliza=0, rueda=0, asa=(0, 0, 0), dosm=(0, -.115, 0, 0, 1))                    # no lleva nada: la puerta y la maza no se ven
def LIB(**k): return con(**{**NADA_, **dict(manoD=CIN_D, manoI=CIN_I, cadera=(.020, -.030, 0), torso=(-6, 0, 0)), **k})
def _libre(p, **k):
    for a, v in {**NADA_, **k}.items(): p[a][:] = v
    return p
def p_libre(t):
    """Los puños en la cintura y el pecho afuera."""
    p = p_idle(t); b = aire(t, T_IDLE/2, .45); s = seno(t, T_IDLE); _libre(p, manoD=CIN_D, manoI=CIN_I); mas(p, torso=(-2, 0, 0), manoD=mm(.004*b, .004*b, .003*s), manoI=mm(-.004*b, .004*b, -.003*s)); return p
PU_D, PU_I = ((.340, 1.110, .620), (-.25, .55, -.80), (-.20, .80, .52)), ((-.400, 1.180, .420), (.30, .60, -.74), (.15, .78, .60))
def GL(**k):
    """En guardia sin arma: los puños arriba, la cabeza baja, como un oso."""
    return con(GU(), **{**NADA_, **dict(manoD=puño('D', *PU_D, polo=(1.0, -.7, -.2)), manoI=puño('I', *PU_I, polo=(1.0, -.7, -.2))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', *NADA_): p[k] = q[k]
    mas(p, manoD=mm(.012*w, .020*b, .020*w), manoI=mm(.010*w, .024*(1 - b), -.020*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .92, .350                                                                                                # 1,0 bloque por segundo, sin contar su porte
T_COR, A_COR = .60, .3985                                                                                               # y 3,0
def ANDA(dy=0.0, dz=0.0, x=0.0, **k):
    """Cómo lleva las armas al andar: la puerta colgada del brazo, de costado, y la maza derecha en el puño, como en una guardia."""
    return {**dict(espL=SIN_MAZ, pta=SIN_PTA), **escudo((1.000 + x, .915 + dy, .145 + dz), (.93, .02, .36), (-.05, 1, .02), polo=(.40, -.2, -1.0)), **espada((-.800, 1.000 + dy, .330 + dz), (-.24, .95, .12), (.6, 0, .8), polo=(.95, -.65, -.5)), **k}
def p_caminar(t):
    """Paseo de montaña: pasos hondos, los hombros que van de lado a lado y la cola que lleva el compás."""
    T = T_CAM; u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); p = con(cadera=(0, -.050, 0), giro=(2, 0, 0), torso=(0, 0, 0), cabeza=(-1, 0, 0), sonrie=(.15, .15), parpadoD=.26, parpadoI=.26, cenoD=3, cenoI=3, **ANDA(.012*h, .030*c, .012*st))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .120, .62, 24, 0, .030, 10, 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .120, .62, 24, 0, -.030, -10, 12)
    mas(p, cadera=(.050*st, .030*h, 0), giro=(0, -7*c, 4.6*st), torso=(1.4*h, 11*c, -7.5*st), cabeza=(-1.2*h, 0, 2.6*st), respira=.6*h, gola=.03*h, cola=(8 + 5*h, 19*math.sin(a + 1.0), 6*math.sin(a + .2)), viento=.45, orejaD=(3*h, 0, 0), orejaI=(3*h, 0, 0), parpadoD=.6*campana(t, .52, .07), parpadoI=.6*campana(t, .52, .07)); return p
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso, sin nada en la mano: k = 0 atrás, 1 adelante."""
    c = mz(V(.700 + abre, .860, -.200), V(.480, 1.060, .540), k); a = mz(V(-.20, .55, .80), V(-.35, .62, -.70), k); d = mz(V(-.05, -.75, .66), V(-.30, .62, .72), k); return puño('D', c, a, d, 'T', polo=(.85, -.25, -1.0))
def p_caminar_libre(t): p = p_caminar(t); c = math.cos(TAU*t/T_CAM); return _libre(p, manoD=_brazo(.5 - .40*c), manoI=espejo_(_brazo(.5 + .40*c)))
def p_correr(t):
    """Una avalancha: el cuerpo adelante, zancadas que retumban, la puerta por delante de un hombro y la lengua afuera. La melena, la frazada y la cola se quedan atrás."""
    T, A = T_COR, A_COR; u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); w = math.sin(a - .3)
    p = con(cadera=(0, -.085, -.010), giro=(13, 0, 0), torso=(8, 0, 0), cabeza=(1, 0, 0), parpadoD=.20, parpadoI=.20, cenoD=5, cenoI=5, sonrie=(.55, .55), boca=15, lengua=(.62, .60), espL=SIN_MAZ, pta=SIN_PTA, **escudo((.985 + .015*st, .965 + .030*h, .330 + .045*c), (.86, .05, .50), (-.10, 1, .16), polo=(.40, -.1, -1.0)), **espada((-.780, .930 + .035*h, .020 - .110*c), (-.34, .20 + .16*w, -.92), (0, 1, 0), d=(.1, -.7, .5), polo=(1.0, -.15, -.7)))
    p['pieD'][:] = pie_ciclo(u, A, .30, .34, 36, 4, .024, 6, 28); p['pieI'][:] = pie_ciclo(u + .5, A, .30, .34, 36, 4, -.024, -6, 28)
    mas(p, cadera=(.028*st, .056*h, 0), giro=(1.8*h, -9*c, 4.4*st), torso=(-3.4*h, 16*c, -6.0*st), cabeza=(1.6*h, 0, 2.0*st), respira=.5 + .5*h, boca=4*h, gola=.05 + .05*h, colaF=(0, 0, 0, .72), cola=(6 + 6*math.sin(2*a + 1.2), 8*math.sin(a + 1.0), 6*math.sin(a - .4)), viento=1.05, tela=(.30, 56), nariz=1.0*h, lengua=(0, .14*h)); return p
def p_correr_libre(t): p = p_correr(t); c = math.cos(TAU*t/T_COR); return _libre(p, manoD=_brazo(.5 - .58*c, .03), manoI=espejo_(_brazo(.5 + .58*c, .03)))

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .46
A_PTA = dict(c=(1.000, 1.130, .160), N=(.90, .10, .42), U=(-.24, 1, .02)); A_MAZ = dict(Q=(-.760, 1.330, .260), eje=(-.42, .88, .20), filo=(.6, 0, .8))
def AIRE(**k):
    """En el aire: las patas encogidas, los brazos abiertos, los ojos enormes y las orejas para arriba. Las montañas no saltan."""
    return con(**{**dict(cadera=(0, .030, 0), giro=(7, 0, 0), torso=(4, 0, 0), cabeza=(8, 0, 0), parpadoD=-.06, parpadoI=-.06, cejaD=.12, cejaI=.12, cenoD=-8, cenoI=-8, pupila=.46, sonrie=(-.1, -.1), boca=10, pieD=pie(.050, .225, .175, 0, 14, 20, 0, 1), pieI=pie(-.050, .110, -.130, 0, -14, 46, 0, 1), gola=.12, cola=(16, 0, 0), orejaD=(4, -40, 6), orejaI=(4, -40, 6), espL=SIN_MAZ, pta=SIN_PTA), **escudo(**A_PTA, polo=(1.0, .1, -.4)), **espada(**A_MAZ, polo=(1.0, -.2, -.5)), **k})
def p_salto():
    a = con(cadera=(0, -.180, -.020), giro=(17, 0, 0), torso=(13, 0, 0), cabeza=(-6, 0, 0), parpadoD=.40, parpadoI=.40, cenoD=8, cenoI=8, **ANDA(-.06, 0)); b = AIRE(cadera=(0, .060, .020), giro=(3, 0, 0), torso=(-7, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.030, .050, -.020, 0, 14, 48, 0, .6), pieI=pie(-.030, .020, -.120, 0, -14, 56, 0, .6), cola=(-10, 0, 0), orejaD=(10, 0, 0), orejaI=(10, 0, 0))
    return claves([(0, a), (.09, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    a = TAU*t/T_AIR; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 10*math.cos(a), 0), orejaD=(0, 6*math.cos(a), 0), orejaI=(0, -6*math.cos(a), 0)); return p
def p_aterriza():
    """Cae con todo su peso, planta la puerta de un golpe y el polvo se levanta."""
    g = QUI(cadera=(.020, -.300, -.040), giro=(20, 0, 0), torso=(19, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.095, 0, .080, 0, 22), pieI=pie(-.110, 0, -.060, 0, -28), parpadoD=.70, parpadoI=.70, boca=4, cola=(-16, 0, 0), orejaD=(20, 0, 0), orejaI=(20, 0, 0), manoD=mano(tuple(en_puerta(PTA, -.230, .800, -.180)), (-.90, .16, .12), (.10, -.30, .95), .34, 'R', polo=(.9, .3, -.9))); g['manoI'][:] = EN_BASTON(.86); m1 = con(AIRE(), cadera=(0, -.05, 0), giro=(10, 0, 0), espL=(.0, *MAZ[1:]), **espada((-.800, 1.080, .420), (-.30, .10, .95), (0, 1, 0), polo=(1.0, -.2, -.5)), **escudo((.930, .930, .330), (.50, .02, .86), (-.05, 1, 0)))
    return claves([(0, AIRE()), (.045, m1), (.090, g), (.150, g), (.32, QUI(cadera=(.020, -.030, 0), torso=(-6, -2, 0))), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .075, V(.26, .04, .16), 3, .65, .36, base=0, abre=.45), polvo(t, .075, V(-.26, .04, -.06), 3, .65, .36, base=3, abre=.45))
T_MON = 1.2
def MO(**k):
    """Montado: las patas en V, la puerta de escudo sobre el costado y la maza derecha, como un caballero. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.560, -.060), giro=(-7, 0, 0), torso=(9, 0, 0), cabeza=(-2, 0, 1), pieD=pie(.300, .030, .430, 0, 38, -58), pieI=pie(-.300, .030, .430, 0, -38, -58), sonrie=(.3, .3), colaF=(.45, 0, 0, 0), cola=(4, 0, 0), espL=SIN_MAZ, pta=SIN_PTA), **escudo((1.010, .960, .330), (.93, .04, .36), (-.05, 1, .10), d=(.30, -.55, .75), polo=(.40, -.2, -1.0), w='T'), **espada((-.640, .960, .440), (-.26, .94, .16), (.6, 0, .8), w='T', polo=(1.0, -.6, -.5)), **k})
def p_monta(t): T = T_MON*2; b = aire(t, T); s = seno(t, T); p = MO(); mas(p, torso=(-2*b, 0, 1.0*s), cabeza=(-1.0*b, 6*s, 1.2*s), respira=1.2*b, cola=(3*b, 16*math.sin(TAU*t/T*3), 0), parpadoD=.7*parpadeo(t, 1.5), parpadoI=.7*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = MO(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), parpadoD=.18, parpadoI=.18, cenoD=3, cenoI=3, sonrie=(.8, .8), boca=16, lengua=(.7, .5), viento=3.4); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, .020*h, 0), manoI=(0, .02*h, 0, 0, .05*h, .05*h, *[0]*11), gola=.08 + .05*h, cola=(9*math.sin(a + 1), 4*h, 0), lengua=(0, .15*h)); return p


# ------------------------------------------------------------------------------ armarlo todo
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in ('mastin_tibetano_pelea', 'mastin_tibetano_paladin', 'mastin_tibetano_gestos'):
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    try: import mastin_tibetano_despeja as DES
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
SIGUE = CL.SIGUE; REPOSO = CL.REPOSO; CL.clips = clips; animar, posar, preparar = CL.animar, CL.posar, CL.preparar
