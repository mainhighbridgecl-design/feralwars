"""Cómo se mueve el Labrador brujo, él y ella. Por fuera, un brujo en serio: encorvado, los dedos en garra, la calavera del báculo por delante. Por dentro es un labrador: olfatea, ladea la cabeza y la cola lo delata.

    import labrador_clips as K; K.animar(m, G, escala)          G: labrador_vivo

El esqueleto está en labrador_huesos.py; los golpes y las quince habilidades, en labrador_pelea.py; las emociones y las gracias, en labrador_gestos.py. Las ayudas de las manos, del báculo
y del horneado son las del Esfinge (esfinge_clips.py): aquí se le cambia lo que hace, no cómo se escribe.
Cada clip sale de un reposo y vuelve a uno: 'I' = Idle, 'G' = Guardia, 'L' = Libre, 'K' = Guardia sin arma. Los nombres y los segundos son los de los gatos.
"""
import math, random
import numpy as np
import labrador_huesos as AH
from labrador_huesos import *
import esfinge_clips as C
from esfinge_clips import el, KB, ELLA, E_, SUELTA_D, SUELTA, PLANTADO, MANO_I0, TA, mm, pie, mano
C.esqueleto, C.inercia, C.PROPIO = AH.esqueleto, AH.inercia, AH.PROPIO
CARA = dict(pupila=1.0, cejaD=.08, cejaI=.08, cenoD=0, cenoI=0, sonrie=(.35, .35), parpadoD=.06, parpadoI=.06)
BASE = dict(C.BASE, **{k: v for k, v in AH.PROPIO.items() if k not in C.BASE}); BASE.update(CARA)
con, mas, claves = posturas(BASE, AH.AT, arco=('manoD', 'manoI'))
for n_, v_ in dict(BASE=BASE, con=con, mas=mas, claves=claves).items(): setattr(C, n_, v_)
from esfinge_clips import *
import esfinge_clips as C
baston, palma, puño, plantado = C.baston, C.palma, C.puño, C.plantado
def olfa(p, t, t0, t1, a=4.0, hz=5.5):
    """Olfatea: la nariz a golpecitos, y la cabeza que la sigue."""
    k = tramo(t, t0, t1, .08, .10); w = max(0, math.sin(TAU*(t - t0)*hz)); mas(p, nariz=-a*k*w, cabeza=(-1.4*k*w, 0, 0), respira=.5*k*w); return k

# ------------------------------------------------------------------------------ quieto
T_IDLE = 6.0
def _fuego(t):
    """Por dónde anda el fueguito que se escapa de la luna del báculo: le da una vuelta por delante de la nariz y se vuelve."""
    u = min(1, max(0, (t - 1.75)/2.75)); a = TAU*(.15 + 1.25*u); return V(el(.05, -.05) + .46*math.cos(a + 1.9), 1.72 + .17*math.sin(2*a) + .035*math.sin(TAU*t*1.7), .90 + .10*math.sin(a)), u
def p_idle(t):
    """El báculo plantado, la mirada seria… y de la luna se le escapa un fueguito. Lo sigue con la nariz, lo olfatea, ladea la cabeza; y la cola, que no sabe disimular."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .70, 3.62, 5.40); p = con(); x, u = _fuego(t); k = tramo(t, 1.75, 4.45, .35, .40)
    gi = curva([(0, 0), (.40, 0), (.85, el(-14, 14)), (1.35, el(-15, 15)), (1.80, 0), (6.0, 0)], t) + k*40*x[0]; ca = k*(-30*(x[1] - 1.76) - 1); la = el(1, -1)*(17*tramo(t, 3.30, 4.20, .16, .26) - 5*tramo(t, 5.0, 5.7, .2, .2)); ol = tramo(t, 2.45, 3.15, .15, .15)
    mas(p, cadera=(.010*s, .009*b - .004, .012*ol), giro=(1.5*ol, .8*s, -.6*s), torso=(-2.0*b + .7 + .12*ca + 4*ol, gi*.14, .8*s), cabeza=(-1.1*b + .62*ca - 5*ol, gi*.82, 1.4*s2 + la), respira=1.45*b - .25, mirada=(k*14*x[0], -k*10*(x[1] - 1.74)), parpadoD=.88*par, parpadoI=.88*par, cejaD=.10*k + .10*(la > 6), cejaI=.10*k, sonrie=(.40*k, .40*k), boca=1.5*k, manoD=mm(.004*s, .008*b, .010*s2),
        orejaD=(0, 0, 14*campana(t, .62, .22) + 9*k), orejaI=(0, 0, 14*campana(t, 5.2, .20) + 9*k), cola=(3 + 3*b, 8*s, 0), colea=.75*tramo(t, 2.35, 4.75, .45, .55), alita=(5*b, 3*b + 9*tramo(t, 2.4, 4.4, .3, .4)*math.sin(TAU*t*2.5)), antena=(3*b, 4*b + 9*k), llama=.10*b)
    olfa(p, t, 2.45, 3.15); return p
def fx_idle(t, W, pos):
    x, u = _fuego(t); lu = pos['LuzB'] if 'LuzB' in pos else pos['Cubo']
    if not 0 < u < 1: return {}
    x = mz(lu, x, suave(u/.18)*(1 - suave((u - .84)/.16))); return {'Fueguito0': (x, rz(.35*math.sin(TAU*t*1.3)) @ ry(2*t), V(1, 1 + .16*math.sin(TAU*t*5.3), 1)*1.15*nace(u, .08, .08))}
T_GUA = 1.60
GUARDIA = dict(Q=(-.545*KB, 1.040, .430), eje=(-.13, .945, .30))
GARRA = lambda y=0.0, z=0.0, x=0.0, ci=.42: palma('D', (.430*KB + x, 1.100 + y, .570*KB + z), (-.16, .72, .67), (-.30, -.55, .78), ci, 'R', polo=(1.0, -.70, -.30), pulgar=.35)          # la mano del conjuro: los dedos en garra, apuntando
def GU(**k):
    """En guardia: agachado, la calavera del báculo por delante y la otra mano en garra, lista."""
    return con(**{**dict(cadera=(-.010, -.120, -.010), giro=(5, -20, 0), torso=(11, -4, 0), cabeza=(-3, 2, el(-3, 4)), parpadoD=.24, parpadoI=.24, cenoD=el(11, 8), cenoI=el(11, 8), cejaD=-.04, cejaI=-.04, pupila=.70, sonrie=(.10, .10), grune=el((.25, .15), (.10, .05)), pieD=pie(.060, 0, .215, 0, 10), pieI=pie(-.090, 0, -.195, 7, -38), manoD=GARRA(), colaF=(.25, 0, 0, .15), cola=(8, 0, 0), orejaD=(4, 4, 0), orejaI=(4, 4, 0), llama=1.25, alita=(16, 12), antena=(4, 8), **baston(**GUARDIA, d=(.42, .1, .90), polo=(1.0, -.70, -.40))), **k})
def p_guardia(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.012*w, -.022*b, .008*w), giro=(0, 1.8*w, 0), torso=(1.6*b, 0, .8*w), cabeza=(-1.4*b, -1.8*w, 1.1*w), respira=1.2*b, cola=(3*b, 15*w, 12*math.sin(a + .8)), parpadoD=.6*campana(t, 1.10, .08), parpadoI=.6*campana(t, 1.10, .08), manoI=mm(.006*w, .014*b, .006*w), manoD=(.014*math.sin(a + .5), .022*b, .014*w, *[0]*6, .12*math.sin(a + 1.0), *[0]*7), llama=.18*b, alita=(4*b, 5*w), antena=(2*b, 3*w)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)
ABIERTA = GARRA
for n_, v_ in dict(p_idle=p_idle, p_guardia=p_guardia, P0=P0, G0=G0, GU=GU, GUARDIA=GUARDIA, ABIERTA=GARRA).items(): setattr(C, n_, v_)
p_libre, p_guardia_libre, GL, L0, GL0 = C.p_libre, C.p_guardia_libre, C.GL, C.L0, C.GL0

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, T_COR = C.T_CAM, C.T_COR; _cam, _cor, _corl = C.p_caminar, C.p_correr, C.p_correr_libre
def p_caminar(t):
    """Paso pesado de perro grande: el báculo marca el compás, las orejas rebotan y la cola barre de lado a lado con la cadera."""
    p = _cam(t); a = TAU*t/T_CAM; h = .5 + .5*math.cos(2*(a - TAU*.30)); mas(p, alita=(4 + 4*h, 3 + 9*math.sin(2*a - .9)), cabeza=(1.2*math.cos(2*a), 0, el(1.5, 2.5)*math.sin(a + .3)), torso=(2, 0, 0), giro=(0, 0, el(1.2, 2.2)*math.sin(a)), antena=(2*h, 6*h)); p['cola'][1] = 24*math.sin(a + .5); p['cola'][2] = 18*math.sin(a - .5); p['sonrie'][:] = (.4, .4); return p
C.p_caminar = p_caminar
def p_correr(t, **k):
    """Corre como corre un labrador: la lengua afuera, las orejas volando y toda la capa atrás."""
    p = _cor(t, **k); a = TAU*t/T_COR; h = math.cos(2*TAU*(t/T_COR - .435)); p['alas'][:] = (el(.22, .34) + .10*h, -30 + 12*h, -14); mas(p, alita=(20, 10 + 14*math.sin(2*a - .6)), orejaD=(-8 - 10*h, 8 + 6*h, 0), orejaI=(-8 - 10*h, 8 + 6*h, 0), boca=5 + 2*h, antena=(0, 14 + 6*h), cabeza=(-2, 0, 0)); p['sonrie'][:] = (.9, .9); p['cenoD'][0] = p['cenoI'][0] = 0; p['grune'][:] = 0; p['lengua'][:] = (.85, .55 + .30*h); p['tela'][:] = (.25, 60); return p
def p_correr_libre(t): p = p_correr(t); C._libre(p); p['manoI'][:] = C.espejo_(C._brazo(.5 + .62*math.cos(TAU*t/T_COR), .03)); return p
C.p_correr, C.p_correr_libre = p_correr, p_correr_libre
p_caminar_libre = C.p_caminar_libre

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE, T_MON = C.T_SAL, C.T_AIR, C.T_ATE, C.T_MON; _AIRE, _MO = C.AIRE, C.MO
def AIRE(**k): return _AIRE(**{**dict(alas=(1, 22, 0), alita=(24, 26), torso=(4, 0, 0), sonrie=(.8, .8), boca=9, cola=(4, 0, 0), orejaD=(-14, 20, 0), orejaI=(-14, 20, 0), antena=(8, -10)), **k})
def MO(**k): return _MO(**{**dict(alita=(14, 8), sonrie=(.7, .7)), **k})
C.AIRE, C.MO = AIRE, MO
def p_salto():
    a = con(cadera=(0, -.185, -.020), giro=(18, 0, 0), torso=(16, 0, 0), cabeza=(-10, 0, 0), manoD=palma('D', (.560*KB, .800, -.240), (.1, -.8, -.5), (-1, 0, 0), .4, 'T'), parpadoD=.30, parpadoI=.30, alas=(.45, 30, -10), alita=(26, 26), **baston((-.62*KB, 1.02, .28), (-.14, .96, .20), d=(.35, 0, .95), w='T'))
    b = con(cadera=(0, .060, .020), giro=(6, 0, 0), torso=(-6, 0, 0), cabeza=(-11, 0, 0), pieD=pie(.030, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.030, .030, -.120, 0, -14, 56, 0, .6), manoD=palma('D', (.700*KB, 1.400, .240), (.50, .75, .35), (-.1, -.6, .7), .30, 'T'), alas=(.95, -44, 12), alita=(10, -16), orejaD=(10, -6, 0), orejaI=(10, -6, 0), boca=10, cejaD=.2, cejaI=.2, **baston((-.64*KB, 1.18, .24), (-.18, .96, .20), d=(.35, 0, .95), w='T'))
    return claves([(0, a), (.10, b), (.18, con(b, alas=(1, -38, 10))), (T_SAL, AIRE())])
def p_aire(t):
    """En el aire la capa se abre como ala de murciélago (en ella, las alas de polilla): dos aletazos por vuelta."""
    T = T_AIR; a = TAU*t/T; w = math.sin(a); f = math.cos(2*a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoD=mm(.03*math.cos(a), .05*f, .04*math.sin(a + .7)), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 14*math.cos(a), 0), orejaD=(0, 8*f, 0), orejaI=(0, 8*f, 0), alita=(0, 16*f)); p['alas'][:] = (1, -2 + 22*f, 6*math.sin(2*a)); return p
def p_aterriza():
    a = con(cadera=(0, -.265, -.040), giro=(20, 0, 0), torso=(18, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.090, 0, .090, 0, 24), pieI=pie(-.090, 0, -.090, 0, -24), manoD=palma('D', (.560*KB, .620, .420), (.25, -.55, .80), (0, -1, .1), .2, 'R'), parpadoD=.45, parpadoI=.45, boca=6, sonrie=(.5, .5), colaF=(.3, 0, 0, 0), cola=(22, 0, 0), orejaD=(12, 0, 0), orejaI=(12, 0, 0), alas=(.85, 26, 0), alita=(26, 26), **plantado(-.020, .040, .02, ug=-.16)); b = con(P0(), cadera=(-.020, .012, 0), torso=(-5, 2, -3), alas=(.30, -20, 0), alita=(12, 4))
    return claves([(0, AIRE()), (.075, a), (.14, a), (.29, b), (T_ATE, P0())])
fx_aterriza, p_monta, p_monta_corre = C.fx_aterriza, C.p_monta, C.p_monta_corre

# ------------------------------------------------------------------------------ armarlo todo
def base():
    return [('Idle_loop', T_IDLE, p_idle, fx_idle, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
            ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
def lista():
    import labrador_pelea as P, labrador_gestos as GE; return base() + P.clips() + GE.clips()
def clips(e, R):
    def T_(f, T):
        def g(t):
            e.tic, e.largo = t, T; p = f(t); w = suave(min(1.0, max(0.0, (float(p['dosm'][0]) - .55)/.40)))
            if w > 0: C.agarra(p, e, w)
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
