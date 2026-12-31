import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from bobtail_huesos import *
import bipedo
from esfinge_cuerpo import S, h_
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido

E_ = {}
ELLA = bool(S['ella'])
def el(a, b): return b if ELLA else a                            # el(lo de él, lo de ella)
KB = el(1.0, .93)                                                # los brazos de ella son más cortos
SUELTA_I = mano((-.505, .845, .150), (.18, .10, .98), (.10, -.98, .16), .30, 'T', polo=(1.0, -.2, -.7))                     # la mano que cuelga relajada
SUELTA_D = tuple(-q if i in (0, 3, 6) else q for i, q in enumerate(SUELTA_I))
MANO_I0 = mano((-.42, 1.02, .45), (0, .4, .9), (0, -.9, .4), 1.0, 'R', polo=(1.0, -.55, -.55))
BASE = dict(cadera=el((.026, -.045, 0), (-.030, -.040, 0)), giro=el((1, 10, -2.2), (0, 14, 3.2)), torso=el((3, 9, 3.2), (2, 8, -4.4)), cabeza=el((-3, 0, -1.6), (-3, 0, 2.6)), parpadoD=el(.24, .18), parpadoI=el(.26, .18), cejaD=.02, cejaI=.05, cenoD=2, cenoI=2, sonrie=(.25, .25), pieD=el(pie(.045, 0, -.050, 0, 26), pie(.030, 0, -.040, 0, 24)), pieI=el(pie(-.050, 0, .070, 0, -16), pie(-.015, 0, .090, 0, -14)), manoD=SUELTA_D, manoI=MANO_I0, **{k: v for k, v in PROPIO.items() if k != 'sonrie'})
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
U2 = -.150                                                       # dónde va la izquierda, bajo la derecha
def kat(c, hoja, filo, dos=1, u2=U2, w='R', polo=(1.0, -.55, -.45), polo2=(1.0, -.55, -.45), d2=None):
    """La katana: c, el puño derecho (la x crece hacia SU derecha); hoja, hacia dónde apunta; filo, hacia dónde mira. dos=1: la izquierda agarra más abajo."""
    e = E_['e']; c = np.array(c, float)*_e; a = uni(np.array(hoja, float)*_e); f = np.array(filo, float)*_e; f = uni(f - a*np.dot(f, a)); c = alc('I', c) if not dos else V(c[0]*KB, 1.312 + (c[1] - 1.312)*KB, c[2]*KB); r = dict(manoI=puño('I', c, a, f, w, polo), vai=0.0, sue=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1), dosm=(0, u2, *f))
    if dos: d = f if d2 is None else uni(np.array(d2, float)*_e); RM = M_(a, cruz(d, a)) @ e.ma['D']['M'].T; r.update(manoD=mano(c + a*u2 - RM @ e.agarre['D'], a, d, 1.0, w, polo2), dosm=(1, u2, *d))
    return r
def _vaina(): K = E_['e'].kat; return K['gv'], K['av'], K['fv']
CADC = lambda: E_['e'].P['Cadera']
def EN_VAINA(fuera=0.0, izq=True, w='T', pul=0.0):
    """La derecha en el mango de la katana guardada (fuera: cuánto ha salido la hoja) y la izquierda en la boca de la vaina, con el pulgar en la guarda. Van pegadas a la cadera: ver pega()."""
    g, a, f = _vaina(); r = dict(manoI=puño('I', g - a*(T.GUARDA + fuera), a, f, w, (1.0, .05, -.55)), vai=1.0 if fuera < 1e-4 else 0.0, dosm=(0, U2, 0, 0, 1), sue=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1))
    if izq: r['manoD'] = puño('D', g + a*(.085 - pul) + V(0, 0, 0), -a, -f*.6 + V(.8, 0, .2), w, (1.0, .10, -1.0), .80)
    return r
def pega(p, l='DI', k=1.0):
    """Las manos pedidas sobre la vaina siguen a la cadera, con el peso que diga k: se convierten del reposo de la cadera a la del torso."""
    e = E_['e']; P = e.P; A = giro(*p['giro']); Tt = A @ giro(*p['torso']); dc = p['cadera']; xt = dc + P['Cadera'] + A @ (P['Torso'] - P['Cadera']); xc = dc + P['Cadera']
    for q in l:
        m_ = p['mano' + q]; x = xc + A @ (m_[:3] - P['Cadera']); y = P['Torso'] + Tt.T @ (x - xt); R = Tt.T @ A; m_[:3] = m_[:3]*(1 - k) + y*k; a, d = R @ m_[3:6], R @ m_[6:9]; m_[3:6] = m_[3:6]*(1 - k) + a*k; m_[6:9] = m_[6:9]*(1 - k) + d*k
    return p
def espejo_(m):
    m = np.array(m, float)
    for i in (0, 3, 6): m[i] = -m[i]
    return m
def en_cab(W, pos, x, y, z): e = E_['e']; return pos['Cabeza'] + W['Cabeza'] @ (h_(x, y, z) - e.P['Cabeza'])
def palma_c(W, pos, l='I', y=0.0, z=0.0):
    e = E_['e']; q = e.ma[l]; return pos['Mano' + l] + W['Mano' + l] @ (e.agarre[l] + q['n']*y + q['d']*z)
def palma_n(W, l='I'): e = E_['e']; return W['Mano' + l] @ e.ma[l]['n']
def filo_(W, pos, x=.9):
    """El punto de la hoja a x de su largo."""
    K = E_['e'].kat; L = T.LARGO(); return pos['Mandoble'] + W['Mandoble'] @ (K['a']*(T.GUARDA + L*x) - K['f']*T.curva_hoja(x))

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
def p_idle(t, libre=False):
    """Tranquilo, con la mano en el mango. Baja un pétalo, lo sigue con los ojos; después el pulgar asoma la hoja un dedo y la vuelve a guardar: ¡clac!, y las orejas saltan."""
    T_ = T_IDLE; b = aire(t, T_/3); s = seno(t, T_); s2 = seno(t, T_/2, .1); par = parpadeo(t, .55, 3.30, 5.30); p = con() if libre else con(**EN_VAINA(pul=0))
    gi = curva([(0, 0), (.70, 0), (1.10, -20), (1.75, -10), (2.35, 14), (2.85, 16), (3.30, 2), (4.40, 0), (6.0, 0)], t); al = curva([(0, 0), (.70, 0), (1.10, -13), (1.75, -4), (2.35, 7), (2.85, 13), (3.30, 2), (6.0, 0)], t); ml = curva([(0, 0), (.62, 0), (.85, -16), (1.75, -4), (2.35, 14), (2.85, 12), (3.20, 0), (6.0, 0)], t)
    c1 = campana(t, 4.62, .06)
    mas(p, cadera=(-.008*s, .010*b - .004, 0), giro=(0, -.8*s, .6*s), torso=(-2.0*b + .7, gi*.10, -.8*s), cabeza=(-1.2*b + al, gi, -1.4*s2 - .25*gi), respira=1.45*b - .25, mirada=(ml, -al*.5 + 1.2*math.sin(TAU*t/T_*2 + 1)), parpadoD=.78*par - .10*tramo(t, .8, 2.9, .2, .3) + .10*c1, parpadoI=.78*par - .10*tramo(t, .8, 2.9, .2, .3) + .10*c1, sonrie=(.35*tramo(t, 1.6, 3.6, .4, .5), .35*tramo(t, 1.6, 3.6, .4, .5)),
        orejaI=(-6*c1, 0, 24*campana(t, .72, .20) + 10*c1), orejaD=(-6*c1, 0, 26*campana(t, 5.45, .22) + 10*c1), cola=(4*b, -10*s - 16*campana(t, 4.72, .10) + 14*campana(t, 4.92, .10), 0), nariz=-2.5*campana(t, 2.75, .16))
    if not libre:
        fu = .055*suave((t - 4.05)/.25)*(1 - suave((t - 4.56)/.06))
        if fu > .0005: p['manoI'][:] = EN_VAINA(fu, izq=False)['manoI']; p['vai'][0] = 0.0
        pega(p)
    return p
def fx_idle(t, W, pos):
    u = (t - .55)/2.45
    if not 0 < u < 1: return {}
    k = nace(u, .10, .14); x = en_cab(W, pos, 0, 0, 1.0); r = pos['Cabeza']; x = r + V(.36*math.cos(u*5.2 + 2.6) , .62 - .74*u, .62 + .10*math.sin(u*7)); return dict(PetaloX0=(x, giro(60*math.sin(u*9), 200*u, 70*math.cos(u*7)), 1.25*k))
T_GUA = 1.60
def GU(**k):
    """En guardia: la hoja al frente a la altura del cuello del otro, las dos manos en el mango, el peso adelante."""
    return con(**{**dict(cadera=(0, -.135, .010), giro=(6, 14, 0), torso=(9, 6, 0), cabeza=(-1, 0, el(-2, 3)), parpadoD=.32, parpadoI=.32, cenoD=el(12, 9), cenoI=el(12, 9), cejaD=0, cejaI=0, sonrie=(0, .1), grune=(.05, .12), pieI=pie(-.070, 0, .235, 0, -6), pieD=pie(.110, 0, -.215, 10, 46), colaF=(.6, 0, 0, 0), cola=(6, 0, 0), orejaD=(8, 4, 0), orejaI=(8, 4, 0), **kat((.030, 1.010, .500), (-.03, .50, .86), (0, -.86, .50))), **k})
def p_guardia(t):
    T_ = T_GUA; a = TAU*t/T_; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(-.010*w, -.022*b, .008*w), giro=(0, -1.6*w, 0), torso=(1.4*b, 0, -.7*w), cabeza=(-1.2*b, 1.4*w, -.8*w), manoI=mm(.010*w, .016*b, .010*w), manoD=mm(.010*w, .016*b, .010*w), respira=1.2*b, cola=(3*b, -12*w, 0), parpadoD=.55*campana(t, 1.10, .08), parpadoI=.55*campana(t, 1.10, .08)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma
T_LIB = 6.0
def _libre(p, **k):
    p['manoD'][:] = SUELTA_D; p['manoI'][:] = SUELTA_I; p['vai'][0] = 0; p['gir'][0] = 0; p['sue'][0] = 0; p['dosm'][0] = 0
    for a, v in k.items(): p[a][:] = v
    return p
def p_libre(t): p = p_idle(t, True); b = aire(t, T_IDLE/3); s = seno(t, T_IDLE); _libre(p); mas(p, manoD=mm(.006*s, .008*b, .012*s), manoI=mm(-.004*s, .008*b, .010*s)); return p
ABIERTA = lambda l, x=.345, y=1.040, z=.560, ci=.32: palma(l, ((1 if l == 'D' else -1)*x*KB, y, z*KB), ((-.10 if l == 'D' else .10), .62, .78), (0, -.70, .66), ci, 'R', polo=(1.0, -.72, -.35), pulgar=.05)
def GL(**k):
    """En guardia sin arma: las dos manos abiertas, con las garras listas."""
    return con(GU(), **{**dict(giro=(4, 22, 0), torso=(7, 4, 0), pieD=pie(.080, 0, -.200, 7, 40), pieI=pie(-.050, 0, .215, 0, -8), dosm=(0, U2, 0, 0, 1), manoD=ABIERTA('D'), manoI=ABIERTA('I', .385, 1.080, .640)), **k})
def p_guardia_libre(t):
    T_ = T_GUA; a = TAU*t/T_; b = .5 - .5*math.cos(a); w = math.sin(a); q, g = p_guardia(t), G0(); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', 'dosm', 'gir', 'vai', 'sue', 'pieD', 'pieI'): p[k] = p[k] + (q[k] - g[k])
    mas(p, manoD=(.010*w, .022*(1 - b), -.016*w, *[0]*6, .10*(1 - b), *[0]*7), manoI=(.010*math.sin(a + .5), .018*b, .014*w, *[0]*6, .10*b, *[0]*7)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM, AP_CAM = .88, .335, .60
def _brazo(k, abre=0.0):
    """El brazo derecho que acompaña el paso: k = 0 atrás, 1 adelante."""
    c = mz(V(-.505*KB - abre, .880, -.150), V(-.410*KB - abre, .990, .410), k); d = mz(V(.02, -.90, .42), V(.22, .10, .96), k); return palma('I', c, d, mz(V(1, 0, .1), V(.85, -.50, 0), k), .35, 'T', polo=(.85, -.35, -1.0), pulgar=.3)
def p_caminar(t, libre=False):
    """Camina derecho y parejo, como quien no tiene apuro: la mano en el mango, el pecho afuera y el pompón marcando el paso."""
    T_ = T_CAM; u = t/T_; a = TAU*u; c, s = math.cos(a), math.sin(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); k = el(1.0, 1.7); p = con(cadera=(0, -.055, 0), giro=(2, 8, 0), torso=(1, 8, 0), cabeza=(-3, 0, 0), sonrie=(.20, .20), parpadoD=.22, parpadoI=.22, **({} if libre else EN_VAINA()))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .110, AP_CAM, 24, 0, el(.010, -.030), el(9, 3), 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .110, AP_CAM, 24, 0, el(-.010, .030), el(-9, -3), 12)
    mas(p, cadera=(.032*st*k, .022*h, 0), giro=(0, -7*c, 3.6*st*k), torso=(1.0*h, 8*c, -5.0*st*k), cabeza=(-1.0*h, 0, 1.4*st*k), respira=.5*h, cola=(6 + 8*h, -20*math.sin(a + 1.0), 0), colaF=(.3, 0, 0, 0), viento=.5, orejaD=(3*h, 0, 0), orejaI=(3*h, 0, 0), parpadoD=.70*campana(t, .50, .07), parpadoI=.70*campana(t, .50, .07)); return p if libre else pega(p)
def p_caminar_libre(t): p = p_caminar(t, True); _libre(p); p['manoI'][:] = _brazo(.5 + .40*math.cos(TAU*t/T_CAM)); p['manoD'][:] = espejo_(_brazo(.5 - .40*math.cos(TAU*t/T_CAM))); return p
T_COR, A_COR = .56, .372
def p_correr(t, T_=T_COR, A=A_COR, k=1.0, libre=False):
    """Corre echado hacia adelante sin soltar el mango: en cualquier paso puede desenvainar."""
    u = t/T_; a = TAU*u; c, s = math.cos(a), math.sin(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55)
    p = con(cadera=(0, -.095, -.010), giro=(17*k, 12, 0), torso=(12*k, 10, 0), cabeza=(0, 0, 0), parpadoD=.24, parpadoI=.24, cenoD=8, cenoI=8, sonrie=(.05, .20), boca=1.5, **({} if libre else EN_VAINA()))
    p['pieD'][:] = pie_ciclo(u, A, .30*k, .34, 38, 4, .015, 6, 30); p['pieI'][:] = pie_ciclo(u + .5, A, .30*k, .34, 38, 4, -.015, -6, 30)
    mas(p, cadera=(.018*st, .050*h, 0), giro=(1.5*h, -8*c, 3.4*st), torso=(-2.8*h, 8*c, -4.6*st), cabeza=(1.2*h, 0, 1.3*st), respira=.5 + .4*h, colaF=(0, 0, 0, .70), cola=(10 + 9*math.sin(2*a + 1.2), -8*math.sin(a + 1.0), 0), viento=.95*k, tela=(.28, 56), orejaD=(-14 + 4*h, 4, 0), orejaI=(-14 + 4*h, 4, 0), nariz=1.0*h); return p if libre else pega(p)
def p_correr_libre(t): p = p_correr(t, libre=True); _libre(p); p['manoI'][:] = _brazo(.5 + .62*math.cos(TAU*t/T_COR), .03); p['manoD'][:] = espejo_(_brazo(.5 - .62*math.cos(TAU*t/T_COR), .03)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .40
def AIRE(**k): return con(**{**dict(cadera=(0, .030, 0), giro=(10, 4, 0), torso=(6, 0, 0), cabeza=(4, 0, 0), parpadoD=.08, parpadoI=.08, cejaD=.10, cejaI=.10, sonrie=(.5, .5), boca=7, pieD=pie(.040, .110, -.130, 0, 12, 46, 0, 1), pieI=pie(-.040, .235, .175, 0, -12, 20, 0, 1), colaF=(.7, 0, 0, 0), cola=(10, 0, 0), orejaD=(-8, 6, 0), orejaI=(-8, 6, 0), manoD=palma('D', (.700*KB, 1.330, .140), (.80, .45, .30), (.2, -.9, .3), .25, 'T', polo=(1.0, -.4, -.5)), **kat((.620, 1.250, .160), (.50, -.30, -.82), (.45, -.85, .0), 0, w='T', polo=(1.0, -.4, -.5))), **k})
def p_salto():
    q = EN_VAINA(); a = pega(con(cadera=(0, -.195, -.020), giro=(20, 10, 0), torso=(16, 6, 0), cabeza=(-8, 0, 0), parpadoD=.30, parpadoI=.30, **q)); b = con(cadera=(0, .060, .020), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.020, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.020, .030, -.120, 0, -14, 56, 0, .6), sonrie=(.6, .6), boca=7, parpadoD=.0, parpadoI=.0, colaF=(0, .4, 0, 0), manoD=palma('D', (.600*KB, 1.560, .260), (.30, .90, .30), (.1, -.3, .9), .20, 'T'), **kat((.560, 1.080, .380), (.62, -.10, .60), (.4, -.9, .1), 0, w='T'))
    return claves([(0, a), (.10, b), (.20, b), (T_SAL, AIRE())])
def p_aire(t):
    T_ = T_AIR; a = TAU*t/T_; w = math.sin(a); p = AIRE(); mas(p, giro=(1.5*w, 0, 2*math.cos(a)), torso=(0, 3*w, 0), manoI=mm(.03*math.cos(a), .04*w, .03*math.sin(a + .7)), manoD=mm(.03*math.sin(a), .05*math.cos(a), .03*w), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(6*w, 12*math.cos(a), 0)); return p
def p_aterriza():
    """Cae con una rodilla casi al suelo y la hoja atrás; al pararse la guarda sin mirar."""
    a = con(cadera=(0, -.330, -.040), giro=(24, 6, 0), torso=(22, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.100, 0, -.090, 0, 24), pieI=pie(-.100, 0, .120, 0, -24), parpadoD=.40, parpadoI=.40, boca=4, sonrie=(.3, .3), colaF=(.8, 0, 0, 0), cola=(20, 0, 0), manoD=palma('D', (.400*KB, .330, .520), (.25, -.55, .80), (0, -.8, -.5), .10, 'R', polo=(1.0, .2, -.4)), **kat((.740, .980, -.100), (.62, .16, -.76), (.3, -.9, .0), 0, polo=(1.0, .3, -.3)))
    b = pega(con(cadera=(.010, -.060, 0), giro=(5, 12, 0), torso=(8, 10, 0), **EN_VAINA(.30)))
    return claves([(0, AIRE()), (.075, a), (.15, a), (.29, b), (.36, P0()), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvo(t, .06, V(.22, .04, -.06), 3, .55, .32, base=0, abre=.45), polvo(t, .06, V(-.22, .04, .16), 3, .55, .32, base=3, abre=.45))
T_MON = 1.2
def MO(**k):
    """Montado: sentado arriba del lomo, las piernas en V por los costados, una mano en la crin y la katana en alto. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), sonrie=(.3, .3), colaF=(0, 0, 0, .60), cola=(10, 0, 0), manoD=puño('D', (.170, .950, .520), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), **kat((.690, 1.180, .300), (.30, .86, .40), (.05, -.42, .90), 0, w='T', polo=(1.0, -.6, -.4))), **k})
def p_monta(t): T_ = T_MON*2; b = aire(t, T_); s = seno(t, T_); p = MO(); mas(p, torso=(-2*b, 0, -1.0*s), cabeza=(-1.0*b, -6*s, -1.2*s), respira=1.1*b, cola=(3*b, -9*s, -6*s), parpadoD=.8*parpadeo(t, 1.5), parpadoI=.8*parpadeo(t, 1.5)); return p
def p_monta_corre(t):
    T_ = .56; a = TAU*t/T_; h = math.sin(a); p = MO(giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), parpadoD=.18, parpadoI=.18, cenoD=3, cenoI=3, sonrie=(.4, .6), boca=4, viento=3.4, tela=(.30, 64)); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, -.02*h, .03*h), manoI=mm(-.05, .06 + .02*h, -.02), cola=(9*math.sin(a + 1), -4*h, 0), orejaD=(-12 + 3*h, 0, 0), orejaI=(-12 + 3*h, 0, 0)); return p

# ------------------------------------------------------------------------------ armarlo todo
def agarra(p, e, w):
    """La izquierda sigue al mango según dónde quedó la derecha."""
    q, o = p['manoI'], p['manoD']; a, d = uni(q[3:6]), uni(q[6:9]); d = uni(d - a*np.dot(d, a)); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; Q = q[:3] + RM @ e.agarre['I'] + a*float(p['dosm'][1]); RD = M_(a, cruz(d, a)); c = Q - RD @ e.ma['D']['M'].T @ e.agarre['D']
    R0 = M_(uni(o[3:6]), cruz(uni(o[6:9]), uni(o[3:6]))); R = mezcla_giro(R0, RD, w); o[:3] = o[:3]*(1 - w) + c*w; o[3:6], o[6:9] = R[:, 0], R[:, 2]; o[9] = o[9]*(1 - w) + w; o[10:13] = o[10:13]*(1 - w) + q[10:13]*w
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, fx_idle, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 30, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in ('bobtail_pelea', 'bobtail_gestos'):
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
