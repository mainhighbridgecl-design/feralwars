"""Animaciones de la Maine Coon jugable: lo de todo el rato (quieta, en guardia, caminar, correr, saltar, montar). Las herramientas son las de maine_coon_clips.py;
las posturas, todas suyas. Los golpes están en maine_coon_hembra_pelea.py; las emociones y las gracias, en maine_coon_hembra_gestos.py.

Quién es: él ruge; ella caza. No gasta un gesto de más. Lleva el mandoble callado, tomado al revés y detrás de la pierna, y recién lo da vuelta cuando va a usarlo:
ese giro en la mano es su firma. Pelea agazapada, con la zarpa libre adelante. Una oreja siempre escucha lo que pasa atrás. Y solo pierde la compostura por una caja.

Los nombres, los segundos y los reposos son los del macho, porque el juego los pide así: 'I' = Idle, 'G' = Guardia, 'L' = Libre, 'K' = Guardia_libre.
"""
import math, os, sys
import numpy as np
from maine_coon_hembra_copias import copia
import maine_coon_hembra_huesos as HH
C = copia('maine_coon_clips', maine_coon_huesos=HH)
globals().update({k: v for k, v in vars(C).items() if not k.startswith('__') and k != 'C'})
DES = copia('maine_coon_despeja'); DES.RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maine_coon_hembra_despeja.json')
PROPIO, esqueleto, inercia = HH.PROPIO, HH.esqueleto, HH.inercia
HOM = C.HOM = {'D': V(.298, 1.322, 0), 'I': V(-.298, 1.322, 0)}

# ------------------------------------------------------------------------------ el mandoble al revés: la hoja sale por el lado del meñique
VUELTA = 172.0                                                  # no son 180 justos: así, al mezclar dos animaciones, la hoja siempre da la vuelta por delante de los dedos
def reves(Q, eje, d, filo=None, ug=0.0, w='R', polo=(.9, -.4, -.7)):
    """El mandoble con el mango en Q y la punta hacia `eje`, tomado al revés. d: hacia dónde siguen los dedos."""
    e = E_['e']; Q, b = np.array(Q, float), uni(np.array(eje, float)); t = math.radians(VUELTA); f = -np.array(d, float); f = uni(f - b*np.dot(f, b)); a = b*math.cos(t) - f*math.sin(t); d_ = b*math.sin(t) + f*math.cos(t); RM = M_(a, cruz(d_, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q - RM @ e.agarre['I'], a, d_, 1.0, w, polo), desliza=-ug, rueda=0.0, arma=VUELTA, dosm=(0, -.115, 0, 0, 1))
    if filo is not None: g = np.array(filo, float); g = uni(g - b*np.dot(g, b)); f0 = f; an = math.degrees(math.atan2(np.dot(cruz(f0, g), b), np.dot(f0, g))); an = -an; r['rueda'] = an - 180*round(an/180)
    return r
_espada = C.espada
def espada(*a, **k):
    if k.get('u2') is None and 'ug' not in k: k.update(ug=-.10, uq=-.10)                 # con una sola mano la toma cerca del pomo: si no, el mango se mete en el pecho y en el brazo
    return {**_espada(*a, **k), 'arma': 0.0}
C.espada = espada
def dos(Q, eje, filo=None, **k): return espada(Q, eje, filo, u2=-.115, ug=.105, **k)
C.dos = dos

COLGADA = mano((-.5158, 1.1004, .5651), (-.20, .66, -.72), (.59, .67, .45), 1.0, 'T')
LADO_D = mano((.478, .830, .170), (-.30, .45, .84), (-.30, -.86, .40), .34, 'T', polo=(1.0, -.25, -.6))                # la izquierda cae al costado, relajada
BASE = dict(cadera=(.030, -.022, 0), giro=(0, 4, -3), torso=(1, 4, 4), cabeza=(2, 3, 4), parpadoD=.10, parpadoI=.13, cenoD=-14, cenoI=-14, cejaD=.09, cejaI=.06, sonrie=(.35, .35), orejaD=(0, 2, 4), orejaI=(5, 10, 40), pieD=pie(.000, 0, -.010, 0, 14), pieI=pie(-.030, 0, .055, 0, -22), manoD=LADO_D, manoI=COLGADA, **{k: v for k, v in PROPIO.items() if k != 'sonrie'})
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI')); C.BASE, C.con, C.mas, C.claves = BASE, con, mas, claves
REPOSO_ARMA = dict(Q=(-.555, .815, .050), eje=(-.40, -.285, -.87), d=(-.30, -.84, .40), filo=(0, 1, -.3), w='T')
def QU(**k): return con(**{**reves(**REPOSO_ARMA), **k})                                                             # como espera: el peso en una cadera y el mandoble callado detrás de la pierna

# ------------------------------------------------------------------------------ quieta
T_IDLE = C.T_IDLE
def p_idle(t):
    """Respira parejo, mira sin mover la cabeza, y la oreja derecha escucha atrás. A mitad de camino oye algo: primero las orejas, después los ojos, recién ahí la cara."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .70, 2.30, 5.05); len_ = campana(t, 5.05, .30); k = tramo(t, 2.45, 3.75, .10, .35); p = QU()
    gi = curva([(0, 0), (1.0, 2), (2.65, 2), (2.95, -24), (3.75, -24), (4.35, 4), (6.0, 0)], t); ml = curva([(0, 0), (.80, 9), (1.60, 9), (1.75, 0), (2.50, 0), (2.62, -16), (3.0, -5), (3.8, -3), (4.4, 0), (6.0, 0)], t)
    mas(p, cadera=(.008*s, .010*b - .004, 0), giro=(0, .8*s, -.6*s), torso=(-2.0*b + .6, .12*gi, .8*s), cabeza=(-1.0*b + 2.0*k, gi, 1.4*s2 - 5.0*k), respira=1.3*b - .22, mirada=(ml, 1.0*math.sin(TAU*t/T*2 + 1) + 2*k), parpadoD=.88*par + .25*len_ - .06*k, parpadoI=.88*par + .25*len_ - .08*k, parpB=(.35*len_, .35*len_), sonrie=(.15*len_, .15*len_), pupila=.45*k,
        manoI=(.004*s, .006*b, .010*s2, *[0]*14), manoD=mm(.005*s, .007*b, .004*s2), gola=.03*b, orejaI=(-3*k, 0, 14*campana(t, 1.25, .13) + 18*campana(t, 4.60, .12) - 30*k), orejaD=(-3*k, 2*k, 20*campana(t, 1.95, .13) - 10*k), cola=(3*b, 6*s, 30*math.sin(TAU*t/T*3 + .4)*(.35 + .65*campana(t, 3.1, .8))), nariz=-3*campana(t, 3.2, .12) - 3*campana(t, 3.5, .12)); return p
T_GUA = C.T_GUA
GUARDIA = dict(Q=(-.552, .995, .006), eje=(-.716, .364, -.596), filo=(.4, .1, -.9), d=(.10, -.42, .80), polo=(1.2, -.33, -.77))
ZARPA = lambda c=(.235, 1.150, .640), d=(-.20, .34, .92), n=(-.15, -.92, .35), ci=.16, **k: palma('D', c, d, n, ci, 'R', **{**dict(polo=(1.0, -.55, -.35), pulgar=.25), **k})
def GU(**k):
    """En guardia: agazapada y de costado, la zarpa izquierda adelante midiendo la distancia y el mandoble listo atrás, donde el otro no lo ve venir."""
    return con(**{**dict(cadera=(-.015, -.185, -.055), giro=(9, -26, 0), torso=(17, -4, 2), cabeza=(-1, 3, -4), parpadoD=.16, parpadoI=.16, cenoD=10, cenoI=10, cejaD=-.02, cejaI=-.02, sonrie=(0, 0), pieD=pie(.050, 0, .265, 0, 14), pieI=pie(-.095, 0, -.265, 16, -42), gola=.08, pupila=.28, colaF=(.10, 0, 0, .45), cola=(10, 0, 0), orejaD=(9, 2, 0), orejaI=(9, 2, 0), manoD=ZARPA()), **espada(**GUARDIA), **k})
C.GU = GU
def p_guardia(t):
    """No rebota: se mece despacio, con la cabeza clavada en el otro. La cola barre y los dedos de la zarpa se abren y se cierran."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.020*w, -.014*b, .012*w), giro=(0, 2.4*w, 1.0*w), torso=(1.0*b, -1.0*w, -1.2*w), cabeza=(-.6*b, -1.2*w, .4*w), respira=.9*b, gola=.03*b, cola=(3*b, 16*w, 14*math.sin(a + .9)), parpadoD=.62*campana(t, 1.05, .08), parpadoI=.62*campana(t, 1.05, .08)); mas(p, manoI=mm(.012*w, .010*b, .012*w)); m_ = p['manoD']; m_[0] += .010*w; m_[1] += .014*b; m_[2] += .018*w; m_[9] += .16*b; return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: la mano derecha cae como la otra; en guardia, las dos zarpas
SUELTA = C.SUELTA = mano((-.500, .835, .150), (.28, .40, .87), (.22, -.90, .30), .34, 'T', polo=(1.0, -.25, -.65))
def _libre(p, **k):
    p['manoI'][:] = SUELTA; p['desliza'][0] = p['rueda'][0] = p['arma'][0] = 0.0
    for a, v in k.items(): p[a][:] = v
    return p
C._libre = _libre
def p_libre(t): p = p_idle(t); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); _libre(p); mas(p, manoI=mm(-.006*s, .008*b, .010*s)); return p
def GL(**k):
    """En guardia sin arma: las dos zarpas abiertas, una adelante y la otra cargada junto al pecho."""
    p = GU(); p['desliza'][0] = p['rueda'][0] = p['arma'][0] = 0.0; return con(p, **{**dict(manoD=ZARPA((.250, 1.190, .620)), manoI=palma('I', (-.300, 1.100, .420), (.18, .52, .84), (.35, -.80, .50), .22, 'R', polo=(1.0, -.6, -.4), pulgar=.25)), **k})
C.GL = GL
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', 'desliza', 'rueda', 'arma', 'dosm'): p[k] = q[k]
    mas(p, manoD=mm(.010*w, .016*b, .022*w), manoI=mm(.012*w, .018*(1 - b), -.018*w)); p['manoD'][9] += .16*b; p['manoI'][9] += .16*(1 - b); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM, T_COR, A_COR = C.T_CAM, C.A_CAM, C.T_COR, C.A_COR
def _brazo(k, abre=0.0, sube=0.0):
    """El brazo izquierdo que acompaña el paso, largo y suelto: k = 0 atrás, 1 adelante."""
    return mano(mz(V(.455 + abre, .850 + sube, -.130), V(.345, .930 + sube, .420), k), mz(V(-.20, .55, .80), V(-.45, .45, .78), k), mz(V(-.10, -.85, .10), V(-.20, -.50, .84), k), .34, 'T', polo=(.75, -.30, -1.0))
ARMA_PASO = dict(Q=(-.540, .850, .020), eje=(-.36, -.150, -.92), d=(-.28, -.86, .35), filo=(0, 1, -.2), w='T')
def p_caminar(t):
    """Camina como si el pasto tuviera oídos: los pies en una misma línea, la cabeza quieta a una altura y la hoja que la sigue a un palmo del suelo."""
    T = T_CAM; u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); p = con(**reves(**ARMA_PASO), cadera=(0, -.062, 0), giro=(3, 0, 0), torso=(3, 0, 0), cabeza=(1, 0, 0), sonrie=(.20, .20), parpadoD=.15, parpadoI=.15, orejaI=(4, 8, 26))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .100, .60, 26, 0, -.062, 5, 14); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .100, .60, 26, 0, .062, -5, 14); p['manoD'][:] = _brazo(.5 - .40*c)
    mas(p, cadera=(.050*st, .015*h, 0), giro=(0, -10*c, 5.6*st), torso=(.6*h, 14*c, -7.0*st), cabeza=(-.4*h, 0, 1.0*st), respira=.4*h, manoI=(0, .008*h, .030*c, *[0]*14), gola=.02*h, cola=(6 + 3*h, 20*math.sin(a + 1.0), 16*math.sin(a + .1)), colaF=(0, 0, 0, .30), viento=.5, orejaD=(2*h, 0, 0), parpadoD=.75*campana(t, .52, .07), parpadoI=.75*campana(t, .52, .07)); return p
def p_caminar_libre(t): p = p_caminar(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .40*math.cos(TAU*t/T_CAM))); return p
ARMA_CORRE = dict(Q=(-.500, .960, -.120), eje=(-.42, .060, -.90), d=(-.18, -.84, .10), filo=(0, 1, .1), w='T')
def p_correr(t, T=T_COR, A=A_COR, k=1.0):
    """Corre baja y larga, como quien ya eligió a su presa: el cuerpo tendido, la cabeza quieta y todo lo que cuelga volando detrás."""
    u = t/T; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(**reves(**ARMA_CORRE), cadera=(0, -.110, -.040), giro=(17*k, 0, 0), torso=(15*k, 0, 0), cabeza=(0, 0, 0), parpadoD=.13, parpadoI=.13, cenoD=5, cenoI=5, sonrie=(.10, .10), pupila=.25)
    p['pieD'][:] = pie_ciclo(u, A, .27*k, .34, 42, 4, -.030, 4, 34); p['pieI'][:] = pie_ciclo(u + .5, A, .27*k, .34, 42, 4, .030, -4, 34); p['manoD'][:] = _brazo(.5 - .62*c, .02, .06)
    mas(p, cadera=(.018*st, .040*h, 0), giro=(2.2*h, -13*c, 3.6*st), torso=(-4.5*h, 22*c, -4.6*st), cabeza=(1.6*h, 0, 1.0*st), respira=.5 + .4*h, manoI=(0, .016*h, .040*c, *[0]*14), gola=.03 + .04*h, colaF=(0, 0, 0, .88), cola=(5 + 6*math.sin(2*a + 1.2), 5*math.sin(a + 1.0), 9*math.sin(a - .4)), viento=1.05*k, tela=(.30, 56), orejaD=(-13 + 4*h, 0, 6), orejaI=(-13 + 4*h, 0, 6)); return p
def p_correr_libre(t): p = p_correr(t); _libre(p); p['manoI'][:] = espejo_(_brazo(.5 + .62*math.cos(TAU*t/T_COR), .02, .06)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE, T_MON = C.T_SAL, C.T_AIR, C.T_ATE, C.T_MON
ARMA_AIRE = dict(Q=(-.600, 1.180, -.120), eje=(-.50, -.38, -.78), d=(-.45, -.55, .25), filo=(0, 1, -.3), w='T', polo=(1.0, .0, -.7))
def AIRE(**k):
    """En el aire: recogida, con la zarpa adelante buscando dónde caer y la cola de timón."""
    return con(**{**reves(**ARMA_AIRE), **dict(cadera=(0, .020, -.010), giro=(12, 0, 0), torso=(12, 0, 0), cabeza=(2, 0, 0), parpadoD=.02, parpadoI=.02, cejaD=.08, cejaI=.08, cenoD=-2, cenoI=-2, sonrie=(.2, .2), pupila=.35, pieD=pie(.030, .250, .215, 0, 10, 24, 0, 1), pieI=pie(-.040, .110, -.160, 0, -10, 50, 0, 1), manoD=palma('D', (.420, 1.180, .560), (.15, .30, .94), (0, -.95, .30), .12, 'T', polo=(1.0, -.4, -.4)), gola=.10, colaF=(.50, 0, 0, .35), cola=(14, 0, 0), orejaD=(-8, 6, 0), orejaI=(-8, 6, 0)), **k})
def p_salto():
    a = con(**reves(**ARMA_PASO), cadera=(0, -.190, -.030), giro=(20, 0, 0), torso=(16, 0, 0), cabeza=(-4, 0, 0), manoD=_brazo(.05), parpadoD=.20, parpadoI=.20); b = con(**reves(**{**ARMA_AIRE, 'Q': (-.520, .960, -.180), 'eje': (-.36, -.62, -.70)}), cadera=(0, .060, .020), giro=(6, 0, 0), torso=(-4, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.020, .060, -.020, 0, 12, 50, 0, .6), pieI=pie(-.020, .030, -.130, 0, -12, 58, 0, .6), manoD=palma('D', (.380, 1.560, .420), (.08, .92, .38), (0, -.38, .92), .10, 'T', polo=(1.0, -.3, -.4)), sonrie=(.2, .2), parpadoD=.02, parpadoI=.02, colaF=(0, .30, 0, .3))
    return claves([(0, a), (.09, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    T = T_AIR; a = TAU*t/T; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 1.5*math.cos(a)), torso=(0, 2*w, 0), manoD=mm(.02*math.cos(a), .03*w, .03*math.sin(a + .7)), pieD=(0, .012*w, .024*w, *[0]*5), pieI=(0, -.012*w, -.024*w, *[0]*5), cola=(7*w, 14*math.cos(a), 0)); p['viento'][0] = 0.0; return p
def p_aterriza():
    """Cae sobre cuatro apoyos blandos: los pies, la zarpa que casi toca el suelo y la cola."""
    a = con(**reves(Q=(-.640, .900, -.080), eje=(-.62, .16, -.76), d=(-.35, -.70, .30), filo=(0, 1, .1), polo=(1.0, .0, -.7)), cadera=(0, -.330, -.080), giro=(24, 0, 0), torso=(26, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.080, 0, .110, 0, 22), pieI=pie(-.080, 0, -.110, 0, -22), manoD=palma('D', (.300, .420, .600), (.10, -.55, .82), (0, -.85, -.5), .06, 'R', polo=(1.0, -.1, -.5)), parpadoD=.35, parpadoI=.35, colaF=(.5, 0, 0, 0), cola=(20, 0, 0)); b = con(P0(), cadera=(.030, .010, 0), torso=(-3, 4, 4))
    return claves([(0, AIRE()), (.075, a), (.13, a), (.29, b), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return polvo(t, .06, V(0, .04, .05), 3, .38, .20, base=0, abre=.45)
def MO(**k):
    """Montada: sentada un poco adelante, con las rodillas apretadas, una mano en la crin y el mandoble acostado detrás, a la altura de la cadera."""
    return con(**{**reves(Q=(-.560, .660, -.020), eje=(-.55, .22, -.80), d=(-.30, -.80, .30), filo=(0, 1, .2), w='R', polo=(1.0, -.2, -.6)), **dict(cadera=(0, -.575, -.030), giro=(-2, 0, 0), torso=(13, 0, 0), cabeza=(-3, 0, 2), pieD=pie(.320, .040, .400, 0, 36, -58), pieI=pie(-.320, .040, .400, 0, -36, -58), manoD=puño('D', (.150, .940, .560), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), sonrie=(.3, .3), colaF=(0, 0, 0, .55), cola=(6, 0, 0)), **k})
def p_monta(t): T = T_MON*2; b = aire(t, T); s = seno(t, T); p = MO(); mas(p, torso=(-2*b, 0, 1.0*s), cabeza=(-1.0*b, 7*s, 1.2*s), respira=1.1*b, cola=(3*b, 9*s, 12*math.sin(TAU*t/T*2)), orejaI=(0, 0, 20*campana(t, 1.0, .12)), parpadoD=.8*parpadeo(t, 1.5), parpadoI=.8*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = MO(giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(0, 0, 0), parpadoD=.15, parpadoI=.15, cenoD=5, cenoI=5, sonrie=(.3, .3), viento=3.4, orejaD=(-10, 0, 0), orejaI=(-10, 0, 0)); mas(p, cadera=(0, .030*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, -.02*h, .03*h), manoI=mm(0, .018*h, .010*h), gola=.06 + .04*h, cola=(9*math.sin(a + 1), 4*h, 0)); return p


# ------------------------------------------------------------------------------ armarlo todo
C.p_idle, C.p_guardia, C.p_libre, C.p_guardia_libre, C.P0, C.G0, C.L0, C.GL0 = p_idle, p_guardia, p_libre, p_guardia_libre, P0, G0, L0, GL0
def _otros():
    L = []
    for n in ('maine_coon_hembra_pelea', 'maine_coon_hembra_gestos'):
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    return L
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')] + _otros()
    def T_(n, f, T):
        def g(t): e.tic = t; p = f(t); return p if DES.APAGADO else DES.aplica(p, DES.en(n, t), e)
        g.sola = f; return g
    def corta(f, T, si):
        if f is None or not si: return f
        def g(t, W, pos): d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, G_, np.asarray(s, float)*k) for n, (x, G_, s) in d.items()}
        return g
    return [(n, T, T_(n, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L]
C.clips = clips
