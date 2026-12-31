"""Cómo se mueve el Angora clérigo, él y ella: sereno, pulcro y de brazos abiertos. La capa de plumas se le abre como lo que es: un par de alas.

    import angora2_clips as K; K.animar(m, G, escala)          G: angora2_vivo

El esqueleto está en angora2_huesos.py; los golpes y las quince habilidades, en angora2_pelea.py; las emociones y las gracias, en angora2_gestos.py. Las ayudas de las manos, del bastón
y del horneado son las del Esfinge (esfinge_clips.py): aquí se le cambia lo que hace, no cómo se escribe.
Cada clip sale de un reposo y vuelve a uno: 'I' = Idle, 'G' = Guardia, 'L' = Libre, 'K' = Guardia sin arma. Los nombres y los segundos son los de los otros gatos.
"""
import math, random
import numpy as np
import angora2_huesos as AH
from angora2_huesos import *
import esfinge_clips as C
from esfinge_clips import el, KB, ELLA, E_, SUELTA_D, SUELTA, PLANTADO, MANO_I0, TA, mm, pie, mano
C.esqueleto, C.inercia, C.PROPIO = AH.esqueleto, AH.inercia, AH.PROPIO
CARA = dict(pupila=1.0, cejaD=.10, cejaI=.10, cenoD=-2, cenoI=-2, sonrie=(.45, .45), parpadoD=.04, parpadoI=.04)
BASE = dict(C.BASE, **{k: v for k, v in AH.PROPIO.items() if k not in C.BASE}); BASE.update(CARA)
con, mas, claves = posturas(BASE, AH.AT, arco=('manoD', 'manoI'))
for n_, v_ in dict(BASE=BASE, con=con, mas=mas, claves=claves).items(): setattr(C, n_, v_)
from esfinge_clips import *
import esfinge_clips as C
baston, palma, puño, plantado = C.baston, C.palma, C.puño, C.plantado
def ale(t, hz=3.2, a=9): return a*math.sin(TAU*t*hz)                                                                       # un aleteo de las alitas

# ------------------------------------------------------------------------------ quieto
T_IDLE = 6.0
def _pluma(t):
    """La plumita que se le suelta del ala: cae meciéndose, y él la sigue con los ojos hasta el suelo."""
    u = min(1, max(0, (t - 2.55)/2.55)); a = 2*TAU*u*1.12; return V(el(.02, -.02) + .30*math.sin(a)*(1 - .35*u) + .14*u, 2.42 - 2.36*u**.92 + .055*math.cos(2*a), .66 + .10*u), u, a
def p_idle(t):
    """El bastón plantado y la otra mano suelta. Las alitas le tiemblan de vez en cuando; se le suelta una plumita, la sigue con los ojos y se queda contento."""
    T = T_IDLE; b = aire(t, T/3); s = seno(t, T); s2 = seno(t, T/2, .1); par = parpadeo(t, .80, 2.30, 5.45); p = con(); x, u, a = _pluma(t); k = tramo(t, 2.55, 5.05, .30, .35)
    gi = curva([(0, 0), (.55, 0), (1.05, el(16, -16)), (1.90, el(17, -17)), (2.45, 0), (6.0, 0)], t) + k*(34*x[0] - 1); ca = k*(-19*(x[1] - 1.62) - 2 if x[1] > 1.62 else -24*(x[1] - 1.62) - 2)
    mas(p, cadera=(.009*s, .010*b - .004, 0), giro=(0, .8*s, -.6*s), torso=(-2.2*b + .7 + .12*ca, gi*.14, .8*s), cabeza=(-1.2*b + .62*ca, gi, 1.6*s2 + el(-1, 1)*k*4*math.sin(a)), respira=1.45*b - .25, mirada=(k*16*x[0], -k*(-14*(x[1] - 1.62) if x[1] < 1.62 else -9*(x[1] - 1.62))), parpadoD=.88*par, parpadoI=.88*par, cejaD=.06*k, cejaI=.06*k, sonrie=(.30*k + .1*b, .30*k + .1*b), boca=1.0*k, manoD=mm(.004*s, .008*b, .010*s2),
        orejaD=(0, 0, 24*campana(t, .72, .22) + 12*campana(t, 5.6, .15)), orejaI=(0, 0, 24*campana(t, 2.20, .20) + 12*campana(t, 5.65, .15)), cola=(3 + 3*b, 9*s + 5*math.sin(TAU*t/T*2 + .7), 20*campana(t, 1.9, .34) - 18*campana(t, 5.35, .30)), nariz=-2.5*campana(t, 1.55, .2) - 2.5*campana(t, 1.80, .2), alita=(5*b, 3*b + 13*tramo(t, 2.18, 2.70, .1, .1)*math.sin(TAU*t*7) + 8*tramo(t, 5.2, 5.5, .08, .1)*math.sin(TAU*t*7)), llama=.10*b)
    return p
def fx_idle(t, W, pos): x, u, a = _pluma(t); return {'Plumita0': (x, rz(1.35*math.cos(a) + 1.57) @ rx(.5 + .4*math.sin(a)) @ ry(a*.5), 1.05*nace(u, .06, .10))} if 0 < u < 1 else {}
T_GUA = 1.60
GUARDIA = dict(Q=(-.545*KB, 1.040, .430), eje=(-.13, .945, .30))
OFRECE = lambda y=0.0, z=0.0, x=0.0, ci=.10: palma('D', (.400*KB + x, 1.030 + y, .600*KB + z), (-.05, .42, .90), (-.25, .82, .30), ci, 'R', polo=(1.0, -.75, -.35), pulgar=.05)          # la mano abierta, la palma hacia arriba
def GU(**k):
    """En guardia: el bastón en alto, la otra mano abierta como quien ofrece algo, y las alitas paradas."""
    return con(**{**dict(cadera=(-.010, -.085, -.010), giro=(3, -20, 0), torso=(5, -4, 0), cabeza=(3, 2, el(-2, 3)), parpadoD=.16, parpadoI=.16, cenoD=el(6, 4), cenoI=el(6, 4), cejaD=.02, cejaI=.02, pupila=.75, sonrie=(.20, .20), grune=(0, 0), pieD=pie(.050, 0, .205, 0, 8), pieI=pie(-.080, 0, -.190, 7, -38), manoD=OFRECE(), colaF=(.35, 0, 0, .05), cola=(8, 0, 0), orejaD=(6, 3, 0), orejaI=(6, 3, 0), llama=1.25, alita=(16, 12), **baston(**GUARDIA, d=(.42, .1, .90), polo=(1.0, -.70, -.40))), **k})
def p_guardia(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.010*w, -.020*b, .008*w), giro=(0, 1.5*w, 0), torso=(1.4*b, 0, .7*w), cabeza=(-1.2*b, -1.5*w, .9*w), respira=1.2*b, cola=(3*b, 13*w, 10*math.sin(a + .8)), parpadoD=.6*campana(t, 1.10, .08), parpadoI=.6*campana(t, 1.10, .08), manoI=mm(.006*w, .014*b, .006*w), manoD=(.010*math.sin(a + .5), .020*b, .012*w, *[0]*6, .08*b, *[0]*7), llama=.18*b, alita=(4*b, 5*w)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)
ABIERTA = OFRECE
for n_, v_ in dict(p_idle=p_idle, p_guardia=p_guardia, P0=P0, G0=G0, GU=GU, GUARDIA=GUARDIA).items(): setattr(C, n_, v_)
p_libre, p_guardia_libre, GL, L0, GL0 = C.p_libre, C.p_guardia_libre, C.GL, C.L0, C.GL0

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, T_COR = C.T_CAM, C.T_COR; _cam, _cor, _corl = C.p_caminar, C.p_correr, C.p_correr_libre
def p_caminar(t):
    """Paso de paseo: el bastón marca el compás, las plumas de atrás se mecen y las alitas rebotan con cada pisada."""
    p = _cam(t); a = TAU*t/T_CAM; h = .5 + .5*math.cos(2*(a - TAU*.30)); mas(p, alita=(4 + 4*h, 3 + 9*math.sin(2*a - .9)), cabeza=(0, 0, el(1, 2)*math.sin(a + .3))); p['sonrie'][:] = (.5, .5); return p
C.p_caminar = p_caminar
def p_correr(t, **k):
    """Corre casi sin pisar: a cada tranco las alas lo empujan."""
    p = _cor(t, **k); a = TAU*t/T_COR; h = math.cos(2*TAU*(t/T_COR - .435)); p['alas'][:] = (.34 + .10*h, -34 + 12*h, -14); mas(p, alita=(20, 10 + 14*math.sin(2*a - .6))); p['sonrie'][:] = (.4, .3); p['cenoD'][0] = p['cenoI'][0] = 0; p['tela'][:] = (.25, 60); return p
def p_correr_libre(t): p = p_correr(t); C._libre(p); p['manoI'][:] = C.espejo_(C._brazo(.5 + .62*math.cos(TAU*t/T_COR), .03)); return p
C.p_correr, C.p_correr_libre = p_correr, p_correr_libre
p_caminar_libre = C.p_caminar_libre

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE, T_MON = C.T_SAL, C.T_AIR, C.T_ATE, C.T_MON; _AIRE, _MO = C.AIRE, C.MO
def AIRE(**k): return _AIRE(**{**dict(alas=(1, 16, 0), alita=(24, 26), torso=(1, 0, 0), sonrie=(.8, .8), boca=6, cola=(4, 0, 0)), **k})
def MO(**k): return _MO(**{**dict(alita=(14, 8), sonrie=(.6, .5)), **k})
C.AIRE, C.MO = AIRE, MO
def p_salto():
    a = con(cadera=(0, -.165, -.020), giro=(16, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), manoD=palma('D', (.560*KB, .820, -.220), (.1, -.8, -.5), (-1, 0, 0), .3, 'T'), parpadoD=.30, parpadoI=.30, alas=(.55, 34, -10), alita=(26, 26), **baston((-.62*KB, 1.02, .28), (-.14, .96, .20), d=(.35, 0, .95), w='T'))
    b = con(cadera=(0, .060, .020), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.020, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -14, 56, 0, .6), manoD=palma('D', (.720*KB, 1.360, .200), (.65, .60, .35), (-.1, -.8, .5), .05, 'T'), alas=(.95, -46, 12), alita=(10, -16), boca=8, cejaD=.2, cejaI=.2, **baston((-.64*KB, 1.18, .24), (-.18, .96, .20), d=(.35, 0, .95), w='T'))
    return claves([(0, a), (.10, b), (.18, con(b, alas=(1, -40, 10))), (T_SAL, AIRE())])
def p_aire(t):
    """En el aire planea: dos aletazos por vuelta."""
    T = T_AIR; a = TAU*t/T; w = math.sin(a); f = math.cos(2*a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoD=mm(.03*math.cos(a), .05*f, .04*math.sin(a + .7)), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 12*math.cos(a), 0), alas=(0, 0, 0), alita=(0, 16*f)); p['alas'][:] = (1, -8 + 24*f, 6*math.sin(2*a)); return p
def p_aterriza():
    a = con(cadera=(0, -.235, -.050), giro=(18, 0, 0), torso=(14, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.080, 0, .080, 0, 22), pieI=pie(-.080, 0, -.080, 0, -22), manoD=palma('D', (.700*KB, .900, .300), (.60, -.25, .75), (0, -1, .1), .1, 'R'), parpadoD=.55, parpadoI=.55, boca=4, sonrie=(.6, .5), colaF=(.3, 0, 0, 0), cola=(20, 0, 0), alas=(.85, 30, 0), alita=(26, 26), **plantado(-.020, .040, .02, ug=-.16)); b = con(P0(), cadera=(-.020, .012, 0), torso=(-5, 2, -3), alas=(.30, -20, 0), alita=(12, 4))
    return claves([(0, AIRE()), (.075, a), (.14, a), (.29, b), (T_ATE, P0())])
fx_aterriza, p_monta, p_monta_corre = C.fx_aterriza, C.p_monta, C.p_monta_corre

# ------------------------------------------------------------------------------ armarlo todo
def lista():
    import angora2_pelea as P, angora2_gestos as GE
    return [('Idle_loop', T_IDLE, p_idle, fx_idle, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, fx_idle, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
            ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')] + P.clips() + GE.clips()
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
