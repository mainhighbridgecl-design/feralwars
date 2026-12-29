"""Animaciones del gato negro jugable, él y ella: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en negro_huesos.py;
los golpes, en negro_pelea.py; las emociones y las gracias, en negro_gestos.py.

Los nombres y los segundos son los de los Maine Coon, para que el juego los use igual. Una daga en cada mano: la D con la hoja por el pulgar, la I al revés (la hoja por el meñique).
Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (las dagas colgando), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia sin arma, 'M' = montado.
"""
import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from negro_huesos import *
import bipedo
from esfinge_cuerpo import S, h_
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido

E_ = {}
ELLA = bool(S['ella'])
def el(a, b): return b if ELLA else a                            # el(lo de él, lo de ella)
KB = el(1.0, .93)                                                # los brazos de ella son más cortos
SUELTA_I = mano((-.505, .845, .150), (.18, .10, .98), (.10, -.98, .16), .30, 'T', polo=(1.0, -.2, -.7))                     # la mano que cuelga relajada
SUELTA_D = tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(SUELTA_I))
CUELGA_D = mano((.560*KB, .905, .150), (.06, -.10, 1.0), (.10, -.95, -.10), 1.0, 'T', polo=(1.0, -.35, -.6))          # mientras no hay esqueleto; p_idle la pide con AR
CUELGA_I = tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(CUELGA_D))
BASE = dict(cadera=el((.034, -.050, 0), (-.046, -.045, 0)), giro=el((1, -8, -2.6), (0, 8, 3.8)), torso=el((2, -4, 4.4), (-1, 4, -5.6)), cabeza=el((-3, 2, -2.0), (-3, -2, 3.0)), parpadoD=el(.20, .16), parpadoI=el(.22, .16), cejaD=.02, cejaI=.05, cenoD=2, cenoI=2, sonrie=(.10, .45), pieD=el(pie(.035, 0, -.050, 0, 22), pie(.045, 0, -.060, 0, 22)), pieI=el(pie(-.060, 0, .085, 0, -18), pie(-.010, 0, .120, 0, -20)), manoD=CUELGA_D, manoI=CUELGA_I, inv=(0, 1), **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'inv')})
con, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)
FR = V(0, 0, 1)

# ------------------------------------------------------------------------------ manos: la daga se pide por dónde va el puño, hacia dónde apunta la hoja y hacia dónde mira el filo
HOM = {'D': V(.300, 1.312, 0), 'I': V(-.300, 1.312, 0)}
_e = V(-1, 1, 1)
def alc(l, c): h = HOM[l]; return h + (np.array(c, float) - h)*KB                                                       # el mismo gesto con los brazos de ella
def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); th = cruz(n, d) if l == 'D' else cruz(d, n); q = e.ma[l]; RM = np.column_stack([d, n, cruz(d, n)]) @ np.column_stack([q['d'], q['n'], cruz(q['d'], q['n'])]).T; a = RM @ q['a']; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)
def puño(l, c, a, d, w='R', polo=(1.0, -.5, -.3), ci=1.0):
    """El puño con el pulgar hacia a y los nudillos hacia d."""
    e = E_['e']; a = uni(np.array(a, float)); d = np.array(d, float); d = uni(d - a*np.dot(d, a)); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, ci, w, polo)
def daga(l, c, hoja, filo, reves=0, w='R', polo=(1.0, -.55, -.45)):
    """La mano l con la daga: c, el puño; hoja, hacia dónde apunta; filo, hacia dónde van los nudillos. reves=1: la hoja sale por el meñique. En la I todo va en espejo: la x crece hacia su lado."""
    k = V(1, 1, 1) if l == 'D' else _e; return puño(l, alc(l, np.array(c, float)*k), np.array(hoja, float)*k*(1 - 2*reves), np.array(filo, float)*k, w, polo)
def AR(D, I):
    """Las dos dagas: D e I = (puño, hoja, filo, al revés, a qué sigue, codo)."""
    q = lambda l, z: daga(l, *z); iv = lambda z: z[3] if len(z) > 3 else 0; return dict(manoD=q('D', D), manoI=q('I', I), inv=(iv(D), iv(I)))
QD, QI = ((.610, .935, .210), (.62, -.30, .74), (.10, -1.0, .10), 0, 'T', (1.0, -.45, -.7)), ((.600, .930, .120), (.78, .18, -.62), (.10, -1.0, .10), 1, 'T', (1.0, -.45, -.7))
def quieta(d=(0, 0, 0), i=(0, 0, 0)): m = lambda Q, v: (tuple(np.array(Q[0]) + np.array(v)), *Q[1:]); return AR(m(QD, d), m(QI, i))
def vaina_(l, w='T', fuera=0.0):
    """La mano en el puño de la daga guardada en la cadera."""
    e = E_['e']; K = e.dagas[l]; a = -K['av']; f = K['Rv'] @ K['f']; return puño(l, K['gv'] - K['av']*fuera, a, f, w, (1.0, .10, -.9), .95)
def ENV(fuera=0.0, v=(1, 1)): return dict(manoD=vaina_('D', fuera=fuera), manoI=vaina_('I', fuera=fuera), inv=(1, 1), vai=v)
def espejo_(m):
    m = np.array(m, float)
    for i in (0, 3, 6): m[i] = -m[i]
    return m
def en_cab(W, pos, x, y, z): e = E_['e']; return pos['Cabeza'] + W['Cabeza'] @ (h_(x, y, z) - e.P['Cabeza'])
def palma_c(W, pos, l='I', y=0.0, z=0.0):
    e = E_['e']; q = e.ma[l]; return pos['Mano' + l] + W['Mano' + l] @ (e.agarre[l] + q['n']*y + q['d']*z)
def palma_n(W, l='I'): e = E_['e']; return W['Mano' + l] @ e.ma[l]['n']
def filo_(W, pos, l='D', x=.9):
    """El punto de la hoja a x de su largo."""
    e = E_['e']; return pos['Daga' + l] + W['Daga' + l] @ (e.dagas[l]['a']*T.LARGO()*x)
def gira(p, l, t, t0, T_, n=1):
    """La voltereta de la daga sobre el dedo."""
    p['gir'][0 if l == 'D' else 1] += 360*n*suave(min(1, max(0, (t - t0)/T_)))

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
    """Las dagas colgando, el peso en una cadera. Las orejas van primero y los ojos después; a mitad de camino mira por encima del hombro y le da una vuelta a la daga sin mirarla."""
    T_ = T_IDLE; b = aire(t, T_/3); s = seno(t, T_); s2 = seno(t, T_/2, .1); par = parpadeo(t, .80, 2.55, 5.05, 5.22); p = con(**quieta())
    gi = curva([(0, 0), (.60, 0), (1.05, 26), (2.05, 28), (2.50, 2), (3.05, 0), (4.60, -8), (4.95, -26), (5.35, -20), (6.0, 0)], t); ml = curva([(0, 0), (.85, 0), (1.00, 10), (2.0, 6), (2.5, 0), (4.5, 0), (4.8, -10), (5.4, -4), (6.0, 0)], t); k = tramo(t, 3.15, 4.15, .18, .30)
    mas(p, cadera=(-.008*s, .010*b - .004, 0), giro=(0, -.8*s, .6*s), torso=(-2.2*b + .7, gi*.14, -.8*s), cabeza=(-1.2*b + 2*k, gi, -1.5*s2 + 5*k), respira=1.45*b - .25, mirada=(ml, 1.2*math.sin(TAU*t/T_*2 + 1)), parpadoD=.80*par + .14*k, parpadoI=.80*par + .04*k, sonrie=(.25*k, .45*k), manoI=mm(-.004*s, .008*b, .010*s2), manoD=mm(.010*s + .19*k, .006*b + .17*k, .22*k),
        orejaI=(0, 0, 26*campana(t, .62, .22) + 14*campana(t, 5.2, .15)), orejaD=(0, 0, 28*campana(t, 4.45, .24) + 12*campana(t, 1.5, .15)), cola=(2 + 3*b, -9*s - 4*math.sin(TAU*t/T_*2 + .7), -26*campana(t, 2.2, .34) + 24*campana(t, 4.2, .40)), nariz=-2.5*campana(t, 1.75, .2))
    u = (t - 3.36)/.60; mas(p, manoD=mm(0, -.05*campana(t, 3.30, .10) + .09*campana(t, 3.42, .10) - .05*campana(t, 4.00, .10), 0))
    if 0 < u < 1:                                                                                                       # la tira, da dos vueltas en el aire y la caza. Girando en la mano, el filo le pasaba por el brazo
        a0 = uni(np.array(QD[1], float)); f0 = np.array(QD[2], float); f0 = uni(f0 - a0*np.dot(f0, a0)); g = TAU*2*u; c = alc('D', QD[0]) + np.array([.010*s + .19*k, .006*b + .17*k, .22*k]); c = c + V(.04, .46*4*u*(1 - u), .14*math.sin(math.pi*u)); p['sueD'][:] = (suave(min(1, u/.09, (1 - u)/.09)), *c, *(a0*math.cos(g) - f0*math.sin(g)), *(f0*math.cos(g) + a0*math.sin(g)))
    return p
T_GUA = 1.60
GD = ((.330, 1.080, .640), (-.30, .52, .80), (-.10, -.75, .60), 0)
GI = ((.170, 1.245, .500), (.88, -.16, .42), (-.10, .25, .95), 1, 'R', (1.0, -.10, -.35))
def GU(**k):
    """En guardia: agazapado, una daga adelante y la otra al revés, cruzada delante del pecho."""
    return con(**{**dict(cadera=(.010, -.165, -.010), giro=(9, -26, 0), torso=(13, -8, 0), cabeza=(-1, 0, el(3, -4)), parpadoD=.30, parpadoI=.30, cenoD=el(11, 8), cenoI=el(11, 8), cejaD=0, cejaI=0, sonrie=(0, .2), grune=(.10, .25), pieD=pie(.060, 0, .245, 0, 6), pieI=pie(-.100, 0, -.215, 10, -48), colaF=(.25, 0, 0, .15), cola=(8, 0, 0), orejaD=(10, 5, 0), orejaI=(10, 5, 0), **AR(GD, GI)), **k})
def p_guardia(t):
    T_ = T_GUA; a = TAU*t/T_; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(-.014*w, -.024*b, .010*w), giro=(0, -2.0*w, 0), torso=(1.4*b, 0, -.9*w), cabeza=(-1.2*b, 1.6*w, -.9*w), manoD=mm(.014*w, .020*b, .016*w), manoI=mm(-.010*math.sin(a + .6), .012*b, .010*w), respira=1.2*b, cola=(3*b, -15*w, -12*math.sin(a + .8)), parpadoD=.55*campana(t, 1.10, .08), parpadoI=.55*campana(t, 1.10, .08)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma
T_LIB = 6.0
def _libre(p, **k):
    p['manoD'][:] = SUELTA_D; p['manoI'][:] = SUELTA_I; p['inv'][:] = 0; p['gir'][:] = 0; p['sueD'][0] = 0
    for a, v in k.items(): p[a][:] = v
    return p
def p_libre(t): p = p_idle(t); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); _libre(p); mas(p, manoD=mm(.006*s, .008*b, .012*s), manoI=mm(-.004*s, .008*b, .010*s)); return p
ABIERTA = lambda l, x=.345, y=1.040, z=.560, ci=.32: palma(l, ((1 if l == 'D' else -1)*x*KB, y, z*KB), ((-.10 if l == 'D' else .10), .62, .78), (0, -.70, .66), ci, 'R', polo=(1.0, -.72, -.35), pulgar=.05)
def GL(**k):
    """En guardia sin arma: las dos manos abiertas, con las garras listas."""
    return con(GU(), **{**dict(giro=(4, 22, 0), torso=(7, 4, 0), pieD=pie(.080, 0, -.200, 7, 40), pieI=pie(-.050, 0, .215, 0, -8), inv=(0, 0), manoD=ABIERTA('D'), manoI=ABIERTA('I', .385, 1.080, .640)), **k})
def p_guardia_libre(t):
    T_ = T_GUA; a = TAU*t/T_; b = .5 - .5*math.cos(a); w = math.sin(a); q, g = p_guardia(t), G0(); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', 'inv', 'gir', 'pieD', 'pieI'): p[k] = p[k] + (q[k] - g[k])
    mas(p, manoD=(.010*w, .022*(1 - b), -.016*w, *[0]*6, .10*(1 - b), *[0]*7), manoI=(.010*math.sin(a + .5), .018*b, .014*w, *[0]*6, .10*b, *[0]*7)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM, AP_CAM = .88, .335, .60
def _brazo(k, abre=0.0):
    """El brazo derecho que acompaña el paso: k = 0 atrás, 1 adelante."""
    c = mz(V(-.505*KB - abre, .880, -.150), V(-.410*KB - abre, .990, .410), k); d = mz(V(.02, -.90, .42), V(.22, .10, .96), k); return palma('I', c, d, mz(V(1, 0, .1), V(.85, -.50, 0), k), .35, 'T', polo=(.85, -.35, -1.0), pulgar=.3)
def _paso(k, reves):
    """La mano con la daga acompaña el paso: k = 0 atrás, 1 adelante."""
    c = mz(V(.585, .900, -.110), V(.500, 1.010, .400), k)
    return ((c, mz(V(.10, -.42, .90), V(-.10, .34, .94), k), (.05, -1.0, .05), 0, 'T', (.85, -.35, -1.0)) if not reves else (c, mz(V(.24, .30, -.92), V(.42, -.46, -.78), k), (.0, -1.0, .10), 1, 'T', (.85, -.35, -1.0)))
def p_caminar(t):
    """Camina bajo y sin ruido: la cadera adelante, los hombros quietos y las hojas pegadas al cuerpo."""
    T_ = T_CAM; u = t/T_; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); k = el(1.0, 1.6); p = con(cadera=(0, -.075, 0), giro=(4, 0, 0), torso=(5, 0, 0), cabeza=(-1, 0, 0), sonrie=(.10, .40), parpadoD=.22, parpadoI=.22, **AR(_paso(.5 - .38*c, 0), _paso(.5 + .38*c, 1)))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .110, AP_CAM, 24, 0, el(.005, -.035), el(6, 3), 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .110, AP_CAM, 24, 0, el(-.005, .035), el(-6, -3), 12)
    mas(p, cadera=(.036*st*k, .020*h, 0), giro=(0, -8*c, 4.0*st*k), torso=(1.0*h, 10*c, -5.6*st*k), cabeza=(-1.0*h, 0, 1.6*st*k), respira=.5*h, cola=(10 + 4*h, -17*math.sin(a + 1.0), -14*math.sin(a + .2)), colaF=(.25, 0, 0, 0), viento=.5, orejaD=(3*h, 0, 0), orejaI=(3*h, 0, 0), parpadoD=.70*campana(t, .50, .07), parpadoI=.70*campana(t, .50, .07)); return p
def p_caminar_libre(t): p = p_caminar(t); _libre(p); p['manoI'][:] = _brazo(.5 + .40*math.cos(TAU*t/T_CAM)); p['manoD'][:] = espejo_(_brazo(.5 - .40*math.cos(TAU*t/T_CAM))); return p
T_COR, A_COR = .56, .372
def p_correr(t, T_=T_COR, A=A_COR, k=1.0):
    """Corre echado hacia adelante, con los brazos atrás y las hojas al viento: el ladrón que ya se va por los techos."""
    u = t/T_; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); at = lambda q, sg: ((.640 + .02*sg*c, .985 + .025*h, -.300 + .07*sg*c), q, (.35, -.90, -.10), 0 if sg > 0 else 1, 'T', (1.0, .10, -.4))
    p = con(cadera=(0, -.095, -.010), giro=(17*k, 0, 0), torso=(14*k, 0, 0), cabeza=(0, 0, 0), parpadoD=.24, parpadoI=.24, cenoD=6, cenoI=6, sonrie=(.10, .40), boca=1.5, **AR(at((.32, -.20, -.95), 1), at((.40, -.10, -.92), -1)))
    p['pieD'][:] = pie_ciclo(u, A, .30*k, .34, 38, 4, .015, 6, 30); p['pieI'][:] = pie_ciclo(u + .5, A, .30*k, .34, 38, 4, -.015, -6, 30)
    mas(p, cadera=(.018*st, .050*h, 0), giro=(1.5*h, -11*c, 3.4*st), torso=(-2.8*h, 15*c, -4.6*st), cabeza=(1.2*h, 0, 1.3*st), respira=.5 + .4*h, colaF=(0, 0, 0, .80), cola=(8 + 5*math.sin(2*a + 1.2), -6*math.sin(a + 1.0), -9*math.sin(a - .4)), viento=.95*k, tela=(.28, 56), orejaD=(-14 + 4*h, 4, 0), orejaI=(-14 + 4*h, 4, 0), nariz=1.0*h); return p
def p_correr_libre(t): p = p_correr(t); _libre(p); p['manoI'][:] = _brazo(.5 + .62*math.cos(TAU*t/T_COR), .03); p['manoD'][:] = espejo_(_brazo(.5 - .62*math.cos(TAU*t/T_COR), .03)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .40
def AIRE(**k): return con(**{**dict(cadera=(0, .030, 0), giro=(10, 0, 0), torso=(6, 0, 0), cabeza=(4, 0, 0), parpadoD=.08, parpadoI=.08, cejaD=.10, cejaI=.10, sonrie=(.4, .7), boca=7, pieD=pie(.040, .110, -.130, 0, 12, 46, 0, 1), pieI=pie(-.040, .235, .175, 0, -12, 20, 0, 1), colaF=(.35, 0, 0, .40), cola=(10, 0, 0), orejaD=(-8, 6, 0), orejaI=(-8, 6, 0), **AR(((.700, 1.280, .140), (.45, .55, .70), (.30, -.70, .50), 0, 'T', (1.0, -.4, -.5)), ((.690, 1.420, .100), (.78, .10, -.60), (.10, .45, .85), 1, 'T', (1.0, -.4, -.5)))), **k})
def p_salto():
    a = con(cadera=(0, -.195, -.020), giro=(20, 0, 0), torso=(16, 0, 0), cabeza=(-8, 0, 0), parpadoD=.30, parpadoI=.30, **AR(((.600, .860, -.140), (.20, -.30, -.90), (.2, -.9, .2), 0, 'T'), ((.600, .840, -.160), (.30, -.10, -.92), (.1, -1, 0), 1, 'T'))); b = con(cadera=(0, .060, .020), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.020, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -14, 56, 0, .6), sonrie=(.5, .7), boca=7, parpadoD=.0, parpadoI=.0, colaF=(0, .30, 0, .3), **AR(((.600, 1.520, .260), (.25, .85, .40), (.1, -.4, .9), 0, 'T'), ((.620, 1.480, .200), (.75, -.30, -.45), (.1, .5, .8), 1, 'T')))
    return claves([(0, a), (.09, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    T_ = T_AIR; a = TAU*t/T_; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoI=mm(.03*math.cos(a), .05*w, .04*math.sin(a + .7)), manoD=mm(.03*math.sin(a), .04*math.cos(a), .03*w), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 12*math.cos(a), 0)); return p
def p_aterriza():
    """Cae como cae un gato: agazapado, una mano al suelo y la otra atrás."""
    a = con(cadera=(0, -.330, -.040), giro=(24, 0, 0), torso=(24, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.100, 0, -.090, 0, 24), pieI=pie(-.100, 0, .120, 0, -24), parpadoD=.40, parpadoI=.40, boca=4, sonrie=(.3, .5), colaF=(.6, 0, 0, 0), cola=(20, 0, 0), **AR(((.780, 1.000, -.200), (.40, .30, -.85), (.2, -.9, 0), 0, 'R', (1.0, .3, -.3)), ((.330, .330, .560), (.92, .10, .20), (0, -.5, .85), 1, 'R', (1.0, .2, -.4)))); b = con(P0(), cadera=(.020, .012, 0), torso=(-4, -2, 3))
    return claves([(0, AIRE()), (.075, a), (.15, a), (.30, b), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .06, V(.22, .04, -.06), 3, .55, .32, base=0, abre=.45), polvo(t, .06, V(-.22, .04, .16), 3, .55, .32, base=3, abre=.45))
T_MON = 1.2
def MO(**k):
    """Montado: sentado arriba del lomo, las piernas en V por los costados, una mano en la crin con su daga guardada y la otra daga en alto. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, -2), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), sonrie=(.2, .5), colaF=(0, 0, 0, .60), cola=(10, 0, 0), manoD=daga('D', (.700, 1.300, .300), (.25, .80, .55), (-.1, -.5, .85), 0, 'T', (1.0, -.6, -.4)), manoI=puño('I', (-.170, .950, .520), (.55, .60, .45), (.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), inv=(0, 1), vai=(0, 1)), **k})
def p_monta(t): T_ = T_MON*2; b = aire(t, T_); s = seno(t, T_); p = MO(); mas(p, torso=(-2*b, 0, -1.0*s), cabeza=(-1.0*b, -6*s, -1.2*s), respira=1.1*b, cola=(3*b, -9*s, -6*s), parpadoD=.8*parpadeo(t, 1.5), parpadoI=.8*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T_ = .56; a = TAU*t/T_; h = math.sin(a); p = MO(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), parpadoD=.18, parpadoI=.18, cenoD=3, cenoI=3, sonrie=(.4, .6), boca=4, viento=3.4, tela=(.30, 64)); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoI=mm(0, -.02*h, .03*h), manoD=mm(.05, .06 + .02*h, -.02), cola=(9*math.sin(a + 1), -4*h, 0), orejaD=(-12 + 3*h, 0, 0), orejaI=(-12 + 3*h, 0, 0)); return p

# ------------------------------------------------------------------------------ armarlo todo
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in ('negro_pelea', 'negro_gestos'):
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    def T_(n, f, T):
        def g(t):
            e.tic, e.largo = t, T; p = f(t)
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
