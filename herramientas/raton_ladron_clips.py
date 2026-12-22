"""Animaciones del Ratón Ladrón (105). El esqueleto y la inercia están en raton_ladron_huesos.py.

Es un ladrón de dibujo animado: encorvado, en puntas de pie, siempre mirando para los costados y muerto de la risa cuando roba. Todo
lo que lleva colgado (saco, botín, farol, cascabel, cintas, orejas) se mueve por inercia, no a mano.
"""
import math
import numpy as np
from prismas import *
from raton_ladron_huesos import *

# ------------------------------------------------------------------------------ pasos
def pie_ciclo(u, A, alto, apoyo, talon=34, puntas=0.0, x=0.0, gi=0.0, lanza=16):
    """Pie en el ciclo: u de 0 a 1 (0 = toca el suelo adelante). A: medio paso; puntas: talón siempre en alto (de puntillas)."""
    u %= 1.0
    if u < apoyo:
        k = u/apoyo; ta = puntas + (talon - puntas)*suave((k - .45)/.55); return pie(x, 0, A*(1 - 2*k), ta, gi)
    k = (u - apoyo)/(1 - apoyo); z = -A + 2*A*(k - .11*math.sin(TAU*k)*(1 - .5*k)); y = alto*math.sin(math.pi*k**.85)**1.05
    inc = curva([(0, 0), (.30, lanza*1.4), (.62, -4), (.88, -lanza*.55), (1, 0)], k); ta = curva([(0, talon), (.35, talon*.55 + 8), (.8, puntas), (1, puntas)], k); return pie(x, y, z, max(0, ta), gi, inc, curva([(0, 0), (.3, -18), (.75, 14), (1, 0)], k))

def aire(t, T, entra=.42):
    u = (t/T) % 1.0; return suave(u/entra) if u < entra else 1 - suave((u - entra)/(1 - entra))
def parpadeo(t, *cu): return max(campana(t, c, .085) for c in cu)


# ------------------------------------------------------------------------------ quieto
T_IDLE = 5.0
def p_idle(t):
    """Encorvado, pasa el peso de un pie al otro, vigila de reojo y hace girar la daga entre los dedos."""
    T = T_IDLE; b = aire(t, 1.667); s1 = seno(t, T); par = parpadeo(t, 1.30, 3.02, 4.45); v = 1 - math.cos(TAU*t/T); p = con()
    mir = curva([(0, 0), (.55, 0), (.70, -9), (1.55, -9), (1.70, 9.5), (2.75, 9.5), (2.92, 0), (5.0, 0)], t); cab = curva([(0, 0), (.62, 0), (.98, -15), (1.60, -17), (2.05, 17), (2.80, 19), (3.30, 2), (5.0, 0)], t)
    gir = 360*ps(t, 3.45, 3.95)
    mas(p, cadera=(.030*s1, -.010 + .011*b, 0), giro=(0, 2.0*s1, 2.6*s1), torso=(-1.5*b + 1.0, cab*.16 - 2.0*s1, -3.4*s1), cabeza=(1.2*seno(t, T/2, .1) + 2.0*campana(t, 1.62, .4), cab, 2.4*s1 + 3.5*seno(t, T, .3) - 3.5*math.sin(TAU*.3)),
        respira=b*.7 - .15, mirada=(mir, 1.6*seno(t, T/2)), parpadoD=par*.75, parpadoI=par*.75, orejaD=(12*campana(t, .95, .16) + 10*campana(t, 1.20, .14), 3*s1, 16*campana(t, 2.35, .45)), orejaI=(12*campana(t, 2.02, .16), 0, 20*campana(t, 1.15, .5) + 15*campana(t, 3.8, .3)),
        olfatea=.55*tramo(t, 3.9, 4.85, .15, .2), vuela=t*4.0, bigotes=3*seno(t, T/4), cejaD=.012*campana(t, 2.2, .5), cejaI=.016*campana(t, 1.2, .5), cenoD=-5*campana(t, 2.2, .5),
        manoD=(0, .010*b - .008*s1, 0, *[0]*14), manoI=(.012*seno(t, T, .1) - .012*math.sin(TAU*.1), .020*b + .016*seno(t, T/3), .010*s1, .10*seno(t, T/3), 0, 0, 0, .12*seno(t, T/3), 0, .22*seno(t, T/5), 0, 0, 0, 0, 0, 0, .15*seno(t, T/5, .2)), daga=gir, cola=(3*seno(t, T), 5*seno(t, T, .1), 3.0, t/T*2), saco=(1.0*b, 0, 1.6*s1))
    p['daga'] = np.array([gir % 360.0]); return p


# ------------------------------------------------------------------------------ andar
T_CAM, A_CAM, B_CAM = .56, .285, .50
def p_caminar(t):
    """Trotecito contento: puntas de pie, cola en alto, el saco rebota."""
    u = t/T_CAM; reb = math.cos(2*TAU*u - .5); g = math.sin(TAU*(u + .06)); g2 = math.cos(TAU*u); p = con(forma=(.55, .45, 0, 0))
    p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_CAM, .150, B_CAM, 40, 10, sg*-.030, sg*7)) for f, sg in ((0, 1), (.5, -1)))
    bz = .115; mas(p, cadera=(-.026*g, .012 - .026*reb, .02), giro=(3, 9*g2, -5.0*g), torso=(3 + 2.2*reb, -17*g2, 6.0*g), cabeza=(-1.5*math.cos(2*TAU*u - 1.3), 2.5*g2, 3.5*g), mirada=(0, 0), parpadoD=-.05, parpadoI=-.05, respira=.2*reb, vuela=t*8/T_CAM*.5, olfatea=.25,
                 manoD=(0, .020*reb + .025*g2, -bz*g2, *[0]*14), manoI=(0, .022*reb - .035*g2, bz*1.15*g2, *[0]*14), cola=(2*reb, 10*g2, 6, u), saco=(2.5*reb, 0, -2.5*g), orejaD=(-6, 2, 0), orejaI=(-6, 2, 0), viento=1.6); return p

T_COR, A_COR, B_COR = .34, .31, .30
def p_correr(t):
    """Arranca con el botín: casi acostado hacia adelante, una mano sujeta la correa del saco, la cola y las cintas atrás."""
    u = t/T_COR; reb = math.cos(2*TAU*(u - .06)); g = math.sin(TAU*(u + .10)); g2 = math.cos(TAU*(u + .02))
    p = con(forma=(0, 1, 0, 0), manoI=mano((-.085, .985, .330), (.55, .80, .05), (.92, -.25, -.22), .9, polo=(1.0, -.35, .1)), manoD=mano((.450, .690, .070), (.12, .55, .85), (-.15, -.62, .75), 1.0, polo=(.75, .1, -1)))
    p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_COR, .235, B_COR, 48, 14, sg*-.045, sg*4, 34)) for f, sg in ((0, 1), (.5, -1)))
    mas(p, cadera=(-.018*g, .035 - .050*reb, .03), giro=(12, 14*g2, -5*g), torso=(17 + 3*reb, -22*g2, 6*g), cabeza=(-6 - 2.5*math.cos(2*TAU*u - 1.6), 0, 3*g), parpadoD=-.12, parpadoI=-.12, respira=.3*reb, vuela=t*4/T_COR, boca=5 + 2*reb, cenoD=6, cenoI=6,
        manoD=(0, .030*reb, -.185*g2, 0, -.25*g2, 0, 0, 0, -.2*g2, *[0]*8), cola=(-2 + 3*reb, 5*g2, 7, u), saco=(5*reb - 3, 0, -4*g), orejaD=(-26, 8, 10), orejaI=(-26, 8, 10), viento=6.0, bigotes=16); return p

T_ACE, A_ACE, B_ACE = 1.70, .215, .60
def p_acechar(t):
    """En puntas de pie, paso largo y exagerado, manitos adelante, mirando a los costados."""
    u = t/T_ACE; g2 = math.cos(TAU*u); g = math.sin(TAU*(u + .06)); reb = math.cos(2*TAU*u - .9); par = parpadeo(t, .42)
    p = con(forma=(.35, 0, .65, 0), manoD=mano((.300, .860, .330), (.10, .97, .25), (-.35, -.05, .95), 1.0, polo=(.8, -.5, -.4)), manoI=mano((-.270, .900, .335), (.62, .30, .35), (.18, -.90, .40), .55, polo=(.8, -.5, -.4)))
    p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_ACE, .250, B_ACE, 44, 30, sg*-.045, sg*6, 30)) for f, sg in ((0, 1), (.5, -1)))
    mas(p, cadera=(-.045*g, -.010 - .030*reb, 0), giro=(4, 6*g2, -4*g), torso=(9 + 3*reb, -9*g2, 6*g), cabeza=(-2 + 2*reb, 20*math.sin(TAU*u), -4*g), mirada=(9*math.sin(TAU*u + .5), 0), parpadoD=.10 + .65*par, parpadoI=.10 + .65*par, respira=.3*math.sin(TAU*u),
        manoD=(0, .020*g2, .035*g2, *[0]*14), manoI=(0, -.020*g2, -.035*g2, *[0]*14), cola=(0, 8*g2, 5, u), orejaD=(0, 0, 14*math.sin(TAU*u)), orejaI=(0, 0, -14*math.sin(TAU*u)), vuela=t*3, olfatea=.4*max(0, math.sin(TAU*u)), saco=(2*reb, 0, -3*g)); return p


# ------------------------------------------------------------------------------ poses de uso repetido
def P0(): return p_idle(0.0)
OCULTO = {}
FUNDA = mano((.405, .700, .035), (.16, -.80, -.58), (.10, -.52, .85), 1.0, polo=(.9, .1, -.7))          # deja la daga en el cinturón
MEDIA_FUNDA = mano((.470, .755, .235), (.42, .02, .90), (-.05, -.95, .10), 1.0, polo=(.9, 0, -.6))
PUNO_I = lambda p, a=(.4, .85, .3), d=(.35, -.1, .95), c=1.0, **k: mano(p, a, d, c, **k)

def llama(fx, t, *L):
    """Junta varios efectos en un solo dict."""
    d = {}
    for q in L: d.update(q)
    return d
def en_mano(e, l, W, pos, ad=.10, an=.055, as_=.0):
    m_ = e.ma[l]; return pos['Mano' + l] + W['Mano' + l] @ (m_['d']*ad*1.16 + m_['n']*an*1.16 + m_['s']*as_)

class Vuela:
    """Pieza suelta: sale de donde estaba, cae, rebota y rueda hasta quedarse quieta. Guarda su estado: hay que llamarla en orden de tiempo."""
    def __init__(s, t0, v, gira, r, rebote=.42, tapa=None, x=None, R=None, piso_R=None):
        s.t0, s.v0, s.w, s.r, s.reb, s.x0, s.R0, s.piso_R = t0, np.asarray(v, float), np.asarray(gira, float), r, rebote, x, R, piso_R; s.st = None
    def __call__(s, t, x=None, R=None):
        if s.st is None or t < s.st['t'] - 1e-6:
            s.st = dict(t=t, x=np.asarray(s.x0 if s.x0 is not None else x, float).copy(), R=(s.R0 if s.R0 is not None else (R if R is not None else I3)).copy(), v=s.v0.copy(), w=s.w.copy(), n=0)
        q = s.st; dt = t - q['t']; n = max(1, int(round(dt*480)))
        for _ in range(n if dt > 0 else 0):
            h = dt/n; q['v'][1] -= G_*h; q['x'] = q['x'] + q['v']*h; g = np.linalg.norm(q['w'])
            if g > 1e-6: q['R'] = eje_giro(q['w'], g*h) @ q['R']
            if q['x'][1] < s.r and q['v'][1] < 0:
                q['x'][1] = s.r; q['n'] += 1; vy = -q['v'][1]*s.reb if q['v'][1] < -1.0 else 0.0; q['v'] = np.array([q['v'][0]*.62, vy, q['v'][2]*.62]); q['w'] = q['w']*(.62 if vy else .80)
        q['t'] = t; R = q['R']
        if s.piso_R is not None and q['n']: R = mezcla_giro(R, s.piso_R, suave(min(1, q['n']/3)))
        return q['x'].copy(), R

def humo(t, t0, c, n=10, r=1.0, dura=.95, sube=.55, abre=.62, sem=3, base=0, nom='Humo'):
    """Bocanadas que se inflan, suben girando y se achican."""
    d = {}; az = random.Random(sem)
    for i in range(n):
        a, r0, y0, dl, sz, g = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.35, 1), az.uniform(-.2, .75), az.uniform(0, .10), az.uniform(.75, 1.15), az.uniform(-1, 1); u = (t - t0 - dl)/dura
        if u <= 0 or u >= 1: continue
        ab = 1 - (1 - min(1, u*1.6))**3; e = (1 - (1 - min(1, u*5))**2)*(1 - max(0, (u - .38)/.62)**1.6); d[f'{nom}{base + i}'] = (np.asarray(c, float) + V(math.sin(a)*abre*r0*ab, y0*ab*.9 + sube*u*u, math.cos(a)*abre*r0*ab)*r, eje_giro(V(.3, 1, .2), g*(1 + 2.2*u) + i), e*sz*r)
    return d
def polvo(t, t0, c, n=5, r=1.0, dura=.42, base=0, dirz=0.0, abre=.34): return {k: v for k, v in humo(t, t0, c, n, r, dura, .10, abre, 11 + base, base, 'Polvo').items()}
def monedas_salta(L, t):
    """L: [(nombre, Vuela, t_fin)]: monedas que saltan y al final se achican."""
    d = {}
    for n, v, t1 in L:
        if t < v.t0: v.st = None; continue
        x, R = v(t); d[n] = (x, R, 1 - ps(t, t1 - .18, t1))
    return d
def estallido(t, t0, c, e=1.0, dura=.20, giro_=0.0, nom='Choque', mira=(0, 0, 1)):
    u = (t - t0)/dura
    if u <= 0 or u >= 1: return {}
    return {nom: (c, lleva(V(0, 0, 1), np.asarray(mira, float)) @ rz(giro_ + u*.8), e*(1 - (1 - min(1, u*3.2))**2)*(1 - max(0, (u - .32)/.68)**1.4))}
def brillo(t, t0, c, i=0, e=1.0, dura=.36, mira=(0, 0, 1)): return {f'Destello{i}': v for v in estallido(t, t0, c, e, dura, .4*i, 'x', mira).values()}


# ------------------------------------------------------------------------------ gracias
T_VIG = 4.4
def p_vigilar(t):
    """Se estira en puntas de pie y alumbra a los lados con el farol de la cola; una oreja gira para cada lado."""
    T = T_VIG; k = curva([(0, 0), (.55, 1), (3.85, 1), (4.4, 0)], t); b = aire(t, 1.4667); par = parpadeo(t, .28, 2.18, 4.05); lado = curva([(0, 0), (.55, -1), (1.55, -1), (2.10, .15), (2.45, 1), (3.55, 1), (4.4, 0)], t); tie = math.sin(TAU*t*2.7)
    q = con(P0(), cadera=(0, .040, .0), torso=(2, 0, 0), cabeza=(-3, 0, 0), forma=(0, 0, 0, 0, 1), pieD=pie(.0, 0, .050, 24, 14), pieI=pie(0, 0, -.030, 26, -18), manoI=mano((-.400, .735, .085), (.35, .62, -.55), (.80, -.42, .30), .85, polo=(1.0, .1, -.55)), manoD=mano((.420, .800, .190), (.10, .92, .30), (-.40, -.30, .85), 1.0, polo=(.9, -.4, -.45)), parpadoD=-.02, parpadoI=.18, cejaD=.018)
    p = mezcla(P0(), q, k); mas(p, cadera=(-.045*lado*k, .008*b + .004*tie*k, 0), giro=(0, 9*lado, -3*lado), torso=(-1.2*b, 12*lado, -5*lado), cabeza=(2*b + 3*abs(lado), 33*lado, 5*lado), mirada=(8*lado, 0), respira=b*.7 - .15, parpadoD=par*.8, parpadoI=par*.8, orejaD=(0, 4, 30*max(0, lado) - 10*max(0, -lado)), orejaI=(0, 4, 30*max(0, -lado) - 10*max(0, lado)),
        cola=(2*b, 20*lado, 2.0, t/T*2), olfatea=.35*k*(abs(lado) > .9), vuela=t*4, bigotes=4*b, saco=(1.5*b, 0, -2*lado)); return p

def mezcla(p, q, w): return {a: p[a]*(1 - w) + q[a]*w for a in p}

T_SOR = 1.30
def _sorpresa():
    a = P0(); ag = con(a, cadera=(0, -.115, .02), torso=(24, 0, 0), cabeza=(14, 0, 0), parpadoD=.95, parpadoI=.95, orejaD=(-20, 10, 0), orejaI=(-20, 10, 0), manoD=mano((.40, .70, .20), (.2, .5, .85), (-.3, -.5, .8), 1), manoI=mano((-.36, .72, .22), (.5, .4, .5), (.2, -.8, .5), .8))
    ar = con(a, cadera=(0, .235, -.02), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-7, 0, 0), parpadoD=-.30, parpadoI=-.30, ojo=1.16, cejaD=.05, cejaI=.05, boca=17, orejaD=(8, -8, 0), orejaI=(8, -8, 0), manoD=mano((.560, 1.120, .130), (.35, .85, .30), (.45, .55, .65), 1.0, polo=(.6, -.9, 0)), manoI=mano((-.560, 1.130, .130), (.35, .60, .60), (-.40, .80, .35), .05, polo=(.6, -.9, 0)),
             pieD=pie(.06, .245, .04, 0, 20, 34), pieI=pie(-.06, .260, -.02, 0, -20, 30), forma=(.2, 0, 1, 0, 0), bigotes=-14)
    ca = con(ar, cadera=(0, -.085, 0), giro=(5, 0, 0), torso=(8, 0, 0), cabeza=(2, 0, 0), pieD=pie(.06, 0, .06, 0, 18), pieI=pie(-.06, 0, -.03, 0, -20), manoD=mano((.500, .900, .240), (.30, .90, .20), (.10, .10, .95), 1.0), manoI=mano((-.490, .930, .240), (.45, .65, .50), (-.10, .72, .60), .1), boca=10)
    mi = con(ca, cadera=(0, -.030, -.03), torso=(3, 0, 0), cabeza=(-2, 0, 0), ojo=1.12, boca=7)
    return claves([(0, a), (.12, ag), (.25, ar), (.31, ar), (.43, ca), (.56, mi), (.92, con(mi, cadera=(0, -.035, -.035))), (T_SOR, a)], suma=lambda p, t: mas(p, cabeza=(0, 0, 2.2*math.sin(TAU*13*t)*tramo(t, .45, .95)), cadera=(.004*math.sin(TAU*13*t + 1)*tramo(t, .45, .95), 0, 0)))
def fx_sorpresa(t, W, pos):
    k = t - .20; e = 0 if k < 0 else (1 + .35*math.exp(-9*k)*math.sin(TAU*3.2*k))*min(1, k/.07)*(1 - ps(t, .95, 1.10)); d = {}
    if e > .01: d['Exclama'] = (V(0, 2.42 + .05*math.sin(TAU*1.4*k), .10), rz(.10*math.sin(TAU*2.2*k)), e*1.25)
    d.update(polvo(t, .40, V(0, .06, .05), 5, .9)); return d

T_OLF = 2.7
def _olfatear():
    a = P0(); h = con(a, cadera=(0, -.030, .06), giro=(8, 0, 0), torso=(16, 0, 0), cabeza=(-13, 0, 0), parpadoD=.62, parpadoI=.62, cejaD=.02, cejaI=.02, manoD=mano((.415, .720, .130), (.10, .60, .80), (-.35, -.55, .75), 1.0), manoI=mano((-.240, .900, .330), (.75, .40, .25), (.15, -.85, .45), .6), orejaD=(14, -4, 0), orejaI=(14, -4, 0), olfatea=1.0, pieI=pie(-.02, 0, -.055, 14, -18))
    hi = con(h, cabeza=(-16, -20, -5), torso=(17, -10, -4), cadera=(-.035, -.028, .07)); hd = con(h, cabeza=(-11, 19, 5), torso=(18, 9, 4), cadera=(.035, -.032, .08)); en = con(h, cabeza=(-3, 5, 0), torso=(6, 3, 0), cadera=(0, .015, .02), parpadoD=-.16, parpadoI=-.16, ojo=1.10, olfatea=0, boca=6, orejaD=(6, -10, 0), orejaI=(6, -10, 0), cejaD=.035, cejaI=.035)
    return claves([(0, a), (.38, h), (.80, hi), (1.10, hi), (1.52, hd), (1.80, hd), (2.02, en), (2.30, con(en, cadera=(0, .005, .02))), (T_OLF, a)], suma=lambda p, t: mas(p, vuela=t*5.2, torso=(-1.5*math.sin(TAU*2.6*t)*float(p['olfatea'][0]), 0, 0), bigotes=5*math.sin(TAU*5.2*t)*float(p['olfatea'][0])))

T_FRO = 3.0
def _frotar():
    """Guarda la daga, se frota las manos con cara de plan malvado y la vuelve a sacar."""
    a = P0(); g = con(a, manoD=FUNDA, cabeza=(6, 14, 3), mirada=(6, -3), torso=(14, 9, 3)); g1 = con(g, funda=1.0)
    jd = mano((.150, .895, .385), (-.30, .90, .30), (-.90, .10, .42), .30, polo=(1, -.25, -.2)); ji = mano((-.150, .880, .400), (.35, .90, .25), (.90, .05, .42), .30, polo=(1, -.25, -.2))
    f = con(a, funda=1.0, manoD=jd, manoI=ji, cadera=(0, -.075, .0), torso=(19, 0, 0), cabeza=(-2, 0, 0), parpadoD=.42, parpadoI=.42, cenoD=8, cenoI=8, boca=4, hombroD=(12, 6), hombroI=(12, 6), orejaD=(-10, 6, 0), orejaI=(-10, 6, 0))
    def su(p, t):
        k = tramo(t, .55, 2.35, .16, .16); w = math.sin(TAU*4.2*t); ri = tramo(t, 1.45, 2.30, .1, .15)*abs(math.sin(TAU*3.4*t)); mas(p, manoD=(0, .030*w*k, .020*w*k, *[0]*14), manoI=(0, -.030*w*k, -.020*w*k, *[0]*14), cadera=(0, .016*ri, 0), hombroD=(6*ri, 0), hombroI=(6*ri, 0), torso=(-3*ri, 0, 2*w*k), cabeza=(-7*ri, 5*math.sin(TAU*.7*t)*k, 4*math.sin(TAU*.7*t + 1)*k), boca=7*ri, mirada=(7*math.sin(TAU*.7*t)*k, 0))
        p['funda'] = np.array([ps(t, .22, .26)*(1 - ps(t, 2.61, 2.65))])
    me = con(g, manoD=MEDIA_FUNDA, cabeza=(4, 8, 2)); return claves([(0, a), (.12, me), (.23, g), (.28, g1), (.58, f), (2.34, f), (2.60, g1), (2.66, g), (2.80, me), (T_FRO, a)], atraso=dict(manoD=0, manoI=0), suma=su)

T_CON = 3.6
def _moneda():
    """Tira una moneda al aire con el pulgar, la sigue con los ojos, la muerde para ver si es buena y la guarda en el saco."""
    a = P0(); pr = con(a, manoI=mano((-.330, .900, .300), (.45, .85, .30), (.35, -.10, .92), .95, pulgar=1.0), cabeza=(8, -14, 0), mirada=(-6, -5), torso=(12, -6, 0)); ba = con(pr, manoI=mano((-.330, .860, .300), (.45, .85, .30), (.35, -.10, .92), .95, pulgar=1.0), cadera=(0, -.070, 0))
    ti = con(pr, manoI=mano((-.330, 1.000, .310), (.45, .85, .30), (.35, .10, .92), .95, pulgar=-.2), cadera=(0, -.005, 0), cabeza=(-20, -10, -4), mirada=(-4, 9), boca=6, parpadoD=-.1, parpadoI=-.1); mi = con(ti, cabeza=(-24, -9, -4), manoI=mano((-.330, .900, .330), (.55, .15, .85), (.30, .85, .45), .10))
    ag = con(ti, manoI=mano((-.330, .905, .330), (.55, .15, .85), (.30, .80, .50), 1.0), cabeza=(8, -14, 0), mirada=(-5, -7), cadera=(0, -.060, 0), torso=(15, -6, 0), boca=0); mu = con(a, manoI=mano((-.175, 1.060, .465), (.10, .85, .50), (.92, .05, .38), .85, polo=(1, -.4, 0)), cabeza=(14, -4, -7), torso=(14, 4, 0), parpadoD=.05, parpadoI=.75, cejaD=.03, boca=9)
    mm = con(mu, boca=1, cabeza=(18, -4, -9)); fe = con(a, manoI=mano((-.260, .960, .400), (.35, .85, .35), (.55, .25, .80), .9), cabeza=(-4, 0, 4), parpadoD=-.12, parpadoI=-.12, ojo=1.08, boca=8, cadera=(0, .010, 0), orejaD=(6, -8, 0), orejaI=(6, -8, 0)); gu = con(a, manoI=mano((-.500, 1.180, .020), (.25, .55, -.75), (-.30, .85, -.40), .2, polo=(.9, -.3, .3)), cabeza=(-6, -28, -8), torso=(9, -14, -5), mirada=(-9, 3), cadera=(-.02, .0, 0))
    def su(p, t): k = tramo(t, 2.02, 2.36, .05, .05); mas(p, cabeza=(3*k*math.sin(TAU*9*t), 0, 0), saco=(-6*campana(t, 3.12, .16), 0, 0)); p['saco_e'] = np.array([1 - .055*campana(t, 3.08, .10)])
    return claves([(0, a), (.34, pr), (.48, ba), (.58, ti), (1.00, mi), (1.34, con(mi, cabeza=(-10, -12, -2), mirada=(-5, 2))), (1.44, ag), (1.62, ag), (1.94, mu), (2.02, mm), (2.36, mm), (2.54, fe), (2.72, fe), (2.94, gu), (3.12, gu), (T_CON, a)], atraso=dict(manoI=0), suma=su)
class FxMoneda:
    def __init__(s, e): s.e = e; s.v = None
    def __call__(s, t, W, pos):
        g = lambda: pos['ManoI'] + W['ManoI'] @ (s.e.ma['I']['d']*.115 + s.e.ma['I']['s']*.075 + s.e.ma['I']['n']*.01); d = {}
        if t < .30: s.v = None; return d
        if t < .56: x, R, e_ = g(), W['ManoI'], ps(t, .30, .38)
        elif t < 1.42:
            if s.v is None: s.v = (g(), )
            u = (t - .56)/.86; x0 = s.v[0]; x1 = V(-.300, 1.02, .44); x = mz(x0, x1, u) + Y1*1.02*4*u*(1 - u); R = ry(.6) @ rx(TAU*5.0*u + .3); e_ = 1
        elif t < 2.93: x, R, e_ = g(), W['ManoI'] @ rx(.5), 1
        elif t < 3.10:
            if len(s.v) < 2: s.v = (*s.v, g())
            u = (t - 2.93)/.17; b = pos['SacoBoca'] + W['SacoBoca'] @ V(0, .10, .02); x = mz(s.v[1], b, u) + Y1*.30*4*u*(1 - u); R = rx(9*u); e_ = 1 - .3*u
        else: return {**d, **brillo(t, 3.10, pos['SacoBoca'] + V(-.05, .20, .15), 1, .8, .30)}
        d['Moneda0'] = (x, R, e_*1.05); d.update(brillo(t, .92, x + V(.05, .07, .06), 0, 1.0, .30)); d.update(brillo(t, 2.40, x + V(.05, .07, .06), 0, 1.3, .34)); return d

T_LIM = 3.2
def _limpiar():
    """Se lava la cara con las dos manos, como los ratones de verdad."""
    a = P0(); g = con(a, manoD=FUNDA, cabeza=(6, 10, 2), torso=(14, 7, 3))
    c = lambda y, z, x: dict(manoD=mano((x, y, z), (-.15, .30, .94), (-.86, .48, .15), .28, 'C', polo=(1, -.5, 0)), manoI=mano((-x, y, z), (.15, .30, .94), (.86, .48, .15), .28, 'C', polo=(1, -.5, 0)))
    b = con(a, funda=1.0, cadera=(0, -.115, 0), torso=(22, 0, 0), cabeza=(17, 0, 0), parpadoD=1, parpadoI=1, orejaD=(-18, 14, 0), orejaI=(-18, 14, 0), forma=(0, 0, 0, 1, 0), **c(1.080, .440, .235)); s1 = con(b, **c(1.170, .330, .300)); s2 = con(b, **c(1.040, .500, .200))
    me = con(g, manoD=MEDIA_FUNDA, cabeza=(4, 6, 1)); K = [(0, a), (.12, me), (.23, g), (.28, con(g, funda=1.0))] + [(.56 + .215*i, s2 if i % 2 == 0 else s1) for i in range(10)] + [(2.80, con(g, funda=1.0)), (2.86, g), (3.0, me), (T_LIM, a)]
    def su(p, t): k = tramo(t, .5, 2.55, .12, .15); mas(p, cabeza=(4*math.sin(TAU*2.33*t)*k, 7*math.sin(TAU*1.16*t)*k, 7*math.sin(TAU*1.16*t + 1)*k), bigotes=12*math.sin(TAU*2.33*t)*k); p['funda'] = np.array([ps(t, .22, .26)*(1 - ps(t, 2.81, 2.85))]); p['feliz'] = np.array([ps(t, .46, .51)*(1 - ps(t, 2.58, 2.63))])
    return claves(K, atraso=dict(manoD=0, manoI=.055), suma=su)

T_RIS = 2.0
def _risa():
    """Se tapa la boca y se le mueven los hombros."""
    a = P0(); r = con(a, manoI=mano((-.150, 1.055, .440), (.10, .92, .30), (.93, .10, .30), .25, polo=(1, -.4, 0)), cadera=(0, -.050, -.02), torso=(15, 5, 0), cabeza=(0, 6, 7), parpadoD=.80, parpadoI=.80, cenoD=-8, cenoI=-8, cejaD=.02, cejaI=.02, hombroD=(14, 4), hombroI=(14, 4), boca=8, orejaD=(-8, 6, 0), orejaI=(-8, 6, 0)); e = con(r, torso=(3, 5, 0), cabeza=(-16, 4, 8), boca=20, cadera=(0, -.020, -.03))
    def su(p, t):
        p['feliz'] = np.array([ps(t, .20, .25)*(1 - ps(t, 1.72, 1.77))]); k = tramo(t, .28, 1.62, .1, .2); w = abs(math.sin(TAU*2.9*t))**1.3; mas(p, cadera=(0, .026*w*k, 0), torso=(-4.5*w*k, 0, 0), cabeza=(5*w*k, 0, 3*math.sin(TAU*1.45*t)*k), hombroD=(9*w*k, 0), hombroI=(9*w*k, 0), boca=6*w*k, saco=(3*w*k, 0, 0))
    return claves([(0, a), (.28, r), (.85, r), (1.10, e), (1.50, e), (1.68, r), (T_RIS, a)], suma=su)


# ------------------------------------------------------------------------------ ataques
T_PUN = .86; G_PUN = .34                                          # G_: segundo en que pega
def _punalada():
    a = P0(); at = con(a, cadera=(0, -.110, -.150), giro=(4, 26, 0), torso=(12, 30, 5), cabeza=(5, -4, 0), manoD=mano((.420, .905, -.080), (-.20, .16, .97), (-.10, -.60, .75), 1.0, polo=(.7, .35, -.9)), manoI=mano((-.280, .930, .420), (.60, .70, .20), (.15, .55, .85), .1), pieD=pie(.03, 0, -.110, 26, 34), pieI=pie(-.03, 0, .040, 0, -10), parpadoD=.42, parpadoI=.42, cenoD=12, cenoI=12, orejaD=(-14, 4, 0), orejaI=(-14, 4, 0))
    go = con(a, cadera=(0, -.135, .235), giro=(16, -24, 0), torso=(24, -34, -6), cabeza=(0, 2, 0), manoD=mano((.150, .930, .930), (-.10, .20, .97), (.0, -.52, .85), 1.0, 'R', polo=(.9, -.4, 0)), manoI=mano((-.470, .820, -.110), (.55, .45, .65), (-.40, -.55, -.65), .8, polo=(.6, .1, -1)), pieD=pie(.04, 0, .345, 0, 4), pieI=pie(-.04, 0, -.150, 46, -14), parpadoD=.05, parpadoI=.05, ojo=1.05, cenoD=14, cenoI=14, boca=16, orejaD=(-24, 6, 0), orejaI=(-24, 6, 0), forma=(0, 1, 0, 0, 0), viento=2.0)
    g2 = con(go, cadera=(0, -.130, .250)); vu = con(a, cadera=(0, -.070, .060), pieD=pie(.02, .050, .200, 0, 10, 10), torso=(16, -8, 0), pieI=pie(-.02, 0, -.090, 20, -18), cenoD=5, cenoI=5)
    return claves([(0, a), (.20, at), (.26, con(at, cadera=(0, -.115, -.160))), (G_PUN, go), (.47, g2), (.66, vu), (T_PUN, a)], ritmo=.45)
def hoja(W, pos, e, u): d, x = W['Daga'], pos['Daga']; m_ = e.ma['D']; a = uni(m_['s']*.86 + m_['d']*.52); return x + d @ (a*u*1.16*1.24)
class FxPunta:
    def __init__(s, e): s.e = e
    def __call__(s, t, W, pos):
        x = hoja(W, pos, s.e, .60); d = estallido(t, G_PUN - .005, x + V(0, 0, .05), .62, .19, .3); d.update(polvo(t, .33, V(.25, .05, .30), 4, .7)); return d

T_TAJ = 1.06; G_TA1, G_TA2 = .31, .60
def _tajo():
    a = P0(); c1 = con(a, cadera=(.03, -.075, -.070), giro=(2, 24, 0), torso=(4, 34, 8), cabeza=(4, -3, 0), manoD=mano((.500, 1.140, -.030), (.35, .60, -.72), (.30, .75, .55), 1.0, polo=(.9, -.2, -.5)), manoI=mano((-.250, .900, .420), (.60, .60, .30), (.25, .30, .90), .2), pieD=pie(.02, 0, -.090, 20, 30), pieI=pie(-.03, 0, .045, 0, -10), parpadoD=.36, parpadoI=.36, cenoD=12, cenoI=12)
    m1 = con(a, cadera=(-.01, -.110, .110), giro=(10, -10, 0), torso=(20, -12, 0), cabeza=(2, 0, 0), manoD=mano((.250, .930, .545), (-.55, .10, .83), (-.62, -.42, .66), 1.0, polo=(.9, .1, 0)), manoI=mano((-.450, .860, .020), (.5, .6, .5), (-.3, -.5, -.3), .7), pieD=pie(.02, 0, .235, 0, 8), pieI=pie(-.03, 0, -.080, 30, -16), cenoD=14, cenoI=14, boca=12, forma=(.3, .7, 0, 0, 0))
    f1 = con(m1, cadera=(-.04, -.115, .110), giro=(10, -30, 0), torso=(22, -40, -8), cabeza=(2, 4, 0), manoD=mano((-.190, .800, .430), (-.94, -.25, .22), (-.35, -.62, -.60), 1.0, polo=(.8, .5, .3))); f1b = con(f1, cadera=(-.045, -.120, .110), torso=(23, -43, -8))
    m2 = con(m1, cadera=(.0, -.080, .135), giro=(8, 8, 0), torso=(10, 14, 4), manoD=mano((.300, .990, .530), (.42, .42, .80), (-.30, .10, .90), 1.0, polo=(.9, -.3, 0))); f2 = con(m1, cadera=(.035, -.040, .100), giro=(4, 24, 0), torso=(-3, 38, 10), cabeza=(-4, -2, 4), manoD=mano((.545, 1.200, .110), (.70, .70, -.10), (.35, .80, .40), 1.0, polo=(.8, -.6, -.2)), manoI=mano((-.420, .820, .160), (.55, .45, .55), (-.1, -.7, .5), .6))
    return claves([(0, a), (.19, c1), (.235, c1), (G_TA1, m1), (.36, f1), (.49, f1b), (G_TA2, m2), (.66, f2), (.78, con(f2, cadera=(.035, -.035, .095))), (T_TAJ, a)], atraso=dict(cadera=-.018, giro=-.014, manoD=.0))

T_GIR = 1.45; G_GIR = .52
def _girar():
    """Se enrosca y da una vuelta y media con el saco volando; queda mareado un ratito."""
    a = P0(); en = con(a, raiz_g=(0, 38, 0), cadera=(0, -.140, 0), torso=(18, 24, 0), cabeza=(8, -16, 0), manoD=mano((.300, .800, .330), (-.75, .35, .55), (-.70, -.45, .40), 1.0), manoI=mano((-.380, .900, .220), (.45, .85, .20), (.80, .10, .55), .9), parpadoD=.45, parpadoI=.45, cenoD=10, cenoI=10)
    ab = lambda g, y=-.050: con(a, raiz_g=(0, g, 0), cadera=(0, y, .02), giro=(2, 0, 0), torso=(8, -10, 0), cabeza=(2, 16, 0), manoD=mano((.640, .960, .090), (.80, .20, .55), (.90, -.10, .42), 1.0, polo=(.3, -1, 0)), manoI=mano((-.640, .980, .090), (.30, .80, .50), (-.92, .15, .30), .1, polo=(.3, -1, 0)), saco=(42, 0, 0), pieD=pie(-.155, 0, -.060, 40, 8), pieI=pie(.040, .200, -.030, 10, -8, 34), boca=15, parpadoD=-.05, parpadoI=-.05, orejaD=(0, 26, 0), orejaI=(0, 26, 0), forma=(0, 1, 0, 0, 0), viento=0)
    fi = con(a, raiz_g=(0, -720, 0), cola_fuerza=.45, cadera=(.03, -.060, 0), torso=(8, 10, 8), cabeza=(6, 8, 10), manoI=mano((-.520, .860, .150), (.55, .50, .55), (-.35, -.35, .80), .1), pieD=pie(.07, 0, .06, 0, 20), pieI=pie(-.08, 0, -.02, 0, -22), parpadoD=.35, parpadoI=.10, cejaI=.03, boca=8)
    def su(p, t): k = tramo(t, .92, 1.36, .08, .14); mas(p, mirada=(7*math.cos(TAU*2.4*t)*k, 7*math.sin(TAU*2.4*t)*k), cabeza=(4*math.sin(TAU*2.4*t)*k, 0, 7*math.cos(TAU*2.4*t)*k), cadera=(.03*math.cos(TAU*2.4*t)*k, 0, 0))
    an = con(a, raiz_g=(0, -720, 0)); return claves([(0, a), (.24, en), (.30, con(en, raiz_g=(0, 42, 0), cadera=(0, -.150, 0))), (.40, ab(-60)), (.58, ab(-350)), (.76, ab(-630)), (.92, fi), (1.12, con(fi, cadera=(-.03, -.055, 0), torso=(8, -6, -6))), (T_GIR, an)], atraso={'manoD': 0, 'manoI': 0, 'cadera': 0, 'giro': 0, 'cabeza': 0}, suma=su)

T_TRA = 1.60; G_TRA = .98
def _trampa():
    """Saca una trampa de ratones de la espalda y la tira: cae armada y se cierra de golpe."""
    a = P0(); bu = con(a, manoI=mano((-.500, .960, -.200), (.35, .50, -.75), (-.35, .10, -.92), .4, polo=(1, -.2, .2)), torso=(6, -26, -4), giro=(4, -14, 0), cabeza=(2, 0, 0), mirada=(-6, 0), parpadoD=.30, parpadoI=.15, cadera=(0, -.060, 0)); ar = con(a, manoI=mano((-.560, .760, -.160), (.60, .30, .70), (-.15, -.75, -.55), .75, polo=(.8, .3, -.8)), torso=(16, -30, -6), giro=(6, -18, 0), cadera=(0, -.110, -.06), cabeza=(4, 2, 0), pieD=pie(.02, 0, .110, 0, 10), pieI=pie(-.03, 0, -.110, 18, -20), cenoD=8, cenoI=8)
    ti = con(a, manoI=mano((-.220, 1.020, .490), (.75, .35, -.45), (.10, .65, .80), .0, polo=(.7, -.8, 0)), torso=(18, 20, 4), giro=(10, 12, 0), cadera=(0, -.050, .130), cabeza=(-2, 0, 0), pieD=pie(.02, 0, .160, 0, 10), pieI=pie(-.03, 0, -.060, 36, -18), boca=12, ojo=1.05, parpadoD=.05, parpadoI=.05)
    mi = con(a, cadera=(0, -.080, -.02), torso=(12, 6, 0), cabeza=(5, 0, 0), manoI=mano((-.200, 1.010, .400), (.45, .80, .30), (.80, .40, .30), .3), hombroD=(12, 0), hombroI=(12, 0), parpadoD=.10, parpadoI=.10, boca=5, orejaD=(-12, 8, 0), orejaI=(-12, 8, 0)); ju = con(mi, cadera=(0, .020, -.03), torso=(5, 0, 0), cabeza=(-6, 0, 5), boca=15, parpadoD=.85, parpadoI=.85, manoI=mano((-.330, .980, .330), (.40, .85, .20), (.40, .30, .80), 1.0))
    return claves([(0, a), (.22, bu), (.30, bu), (.44, ar), (.56, ti), (.66, ti), (.88, mi), (G_TRA, mi), (1.08, ju), (1.28, ju), (T_TRA, a)], suma=lambda p, t: p.__setitem__('feliz', np.array([ps(t, 1.04, 1.08)*(1 - ps(t, 1.36, 1.40))])))
class FxTrampa:
    def __init__(s, e): s.e = e; s.x0 = None
    def __call__(s, t, W, pos):
        if t < .22 or t > 1.56: s.x0 = None; return {}
        fin = V(-.05, .024, 1.90); g = en_mano(s.e, 'I', W, pos, .12, .04)
        if t < .555: x, R, e_ = g, W['ManoI'] @ rx(1.1), .75*ps(t, .22, .32)
        else:
            if s.x0 is None: s.x0 = (g, W['ManoI'] @ rx(1.1))
            u = min(1, (t - .555)/.30); x = mz(s.x0[0], fin, u) + Y1*.55*4*u*(1 - u); b = campana(t, .90, .05); x = x + Y1*.05*b; R = mezcla_giro(s.x0[1], ry(.16), suave(u)) @ rx(-TAU*suave(u)) if u < 1 else ry(.16); e_ = .75 + .45*suave(u)
        golpe = t - G_TRA; ci = 0 if golpe < 0 else min(1, golpe/.035); re = math.exp(-14*max(0, golpe))*abs(math.sin(TAU*9*max(0, golpe)))*.10*(golpe > .035); x = x + Y1*(.14*math.exp(-9*max(0, golpe - .03))*abs(math.sin(TAU*4.2*max(0, golpe - .03)))*(golpe > .03)); e_ *= 1 - ps(t, 1.36, 1.52)
        d = {'FxTrampa': (x, R, e_), 'FxBarra': (x + R @ V(0, .036, 0)*e_, R @ rx(-math.pi*(1 - ci) - re*2 if ci < 1 else -re*2), e_)}; d.update(estallido(t, G_TRA + .02, V(-.05, .20, 1.98), .85, .22, .2, mira=(0, .5, 1))); d.update(polvo(t, .85, fin, 4, .6)); return d

T_BOM = 1.15; G_BOM = .46
def _bomba():
    """Bomba de humo contra el piso: desaparece."""
    a = P0(); sa = con(a, manoI=mano((-.440, 1.260, .120), (.45, .60, .55), (-.05, .92, .30), .7, polo=(.9, -.4, .2)), cadera=(0, .010, -.02), torso=(-4, -10, 0), cabeza=(-6, 4, 4), boca=12, parpadoD=.25, parpadoI=.55, cenoD=6, cenoI=6); sb = con(sa, manoI=mano((-.460, 1.300, .040), (.45, .50, .65), (-.05, .85, -.30), .8, polo=(.9, -.4, .2)), torso=(-9, -14, 0), cadera=(0, .030, -.04))
    ti = con(a, manoI=mano((-.200, .780, .480), (.80, .30, -.20), (.10, -.80, .55), .0, polo=(.9, .1, 0)), cadera=(0, -.130, .06), torso=(32, 12, 0), giro=(12, 6, 0), cabeza=(10, 0, 0), boca=10, orejaD=(-16, 8, 0), orejaI=(-16, 8, 0)); en = con(ti, cadera=(0, -.170, .0), torso=(26, 0, 0), cabeza=(6, 0, 0), manoI=GARRITA, tam=1.0); no = con(en, tam=.002, cadera=(0, -.05, 0))
    return claves([(0, a), (.20, sa), (.33, sb), (.43, ti), (.54, en), (.68, no), (T_BOM, no)], atraso=dict(manoI=0, cadera=0))
class FxBomba:
    def __init__(s, e): s.e = e; s.x0 = None
    def __call__(s, t, W, pos):
        g = en_mano(s.e, 'I', W, pos, .13, .05); d = {}
        if t < .06: s.x0 = None; return d
        if t < .415: d['Bomba'] = (g, W['ManoI'], ps(t, .06, .16))
        elif t < G_BOM:
            if s.x0 is None: s.x0 = g
            u = (t - .415)/(G_BOM - .415); d['Bomba'] = (mz(s.x0, V(-.05, .09, .52), u), rx(7*u), 1)
        d.update(humo(t, G_BOM, V(0, .30, .10), 10, 1.55, .66, .55, .60)); d.update(estallido(t, G_BOM, V(-.05, .20, .55), 1.0, .16)); return d

T_APA = 1.05
def _aparecer():
    a = P0(); no = con(a, tam=.002, cadera=(0, .02, 0), giro=(0, 0, 0)); ag = con(a, tam=1.0, cadera=(0, -.165, 0), torso=(28, 0, 0), cabeza=(10, 0, 0), parpadoD=.5, parpadoI=.5, manoD=mano((.330, .820, .330), (-.60, .60, .55), (-.60, -.30, .70), 1.0), manoI=mano((-.300, .840, .340), (.60, .50, .50), (.60, -.30, .70), .5), orejaD=(-14, 10, 0), orejaI=(-14, 10, 0))
    sa = con(a, cadera=(0, .270, .02), giro=(-4, 0, 0), torso=(-6, 0, 0), cabeza=(-3, 0, 0), manoD=mano((.590, 1.080, .180), (.45, .85, .30), (.55, .30, .75), 1.0, polo=(.6, -.9, 0)), manoI=mano((-.590, 1.080, .180), (.35, .75, .50), (-.45, .60, .65), .0, polo=(.6, -.9, 0)), ojo=1.10, parpadoD=-.18, parpadoI=-.18, boca=24, pieD=pie(.08, .290, .10, 0, 24, 8), pieI=pie(-.08, .290, .02, 0, -24, 14), orejaD=(4, -6, 0), orejaI=(4, -6, 0), bigotes=-10)
    ca = con(sa, cadera=(0, -.120, .02), giro=(6, 0, 0), torso=(16, 0, 0), cabeza=(4, 0, 0), pieD=pie(.08, 0, .10, 0, 20), pieI=pie(-.08, 0, .0, 0, -22), boca=14, parpadoD=.1, parpadoI=.1, ojo=1.0, manoD=mano((.500, .840, .270), (.30, .85, .45), (-.10, -.20, .95), 1.0), manoI=mano((-.490, .860, .270), (.45, .70, .45), (-.05, .10, .95), .3))
    return claves([(0, no), (.10, no), (.24, ag), (.32, ag), (.45, sa), (.50, sa), (.64, ca), (T_APA, a)], atraso=dict(cadera=0, giro=0))
def fx_aparecer(t, W, pos): d = humo(t, -.02, V(0, .30, .05), 10, 1.5, .70, .5, .60, 8); d.update(polvo(t, .61, V(0, .05, .08), 5, .9)); return d

T_ROB = 1.45; G_ROB = .40
def _robar():
    """El manotazo: se estira entero, agarra y sale riéndose con las monedas al saco."""
    a = P0(); at = con(a, cadera=(0, -.130, -.130), giro=(6, -20, 0), torso=(16, -28, -4), cabeza=(3, 2, 0), manoI=mano((-.450, .780, -.120), (.55, .45, .60), (-.10, -.55, .60), .5, polo=(.7, .3, -.9)), manoD=mano((.400, .800, .320), (.05, .85, .50), (-.45, -.35, .75), 1.0), pieI=pie(-.03, 0, -.130, 24, -30), pieD=pie(.02, 0, .060, 0, 10), parpadoD=.40, parpadoI=.40, cenoD=8, cenoI=8, orejaD=(-14, 5, 0), orejaI=(-14, 5, 0))
    go = con(a, cadera=(-.02, -.165, .270), giro=(14, 24, 0), torso=(18, 32, 4), cabeza=(-9, -4, 0), manoI=mano((-.190, .800, 1.000), (.85, .50, .05), (.02, .16, .98), .0, 'R', polo=(.9, -.3, 0)), manoD=mano((.480, .800, -.130), (.20, .50, -.80), (.10, -.60, -.55), 1.0, polo=(.6, .2, -1)), pieI=pie(-.04, 0, .350, 0, -6), pieD=pie(.04, 0, -.120, 48, 14), boca=17, parpadoD=-.10, parpadoI=-.10, ojo=1.08, orejaD=(-26, 8, 0), orejaI=(-26, 8, 0), forma=(0, 1, 0, 0, 0), viento=2)
    ag = con(go, manoI=mano((-.190, .800, .990), (.85, .50, .05), (.02, .16, .98), 1.0, 'R', polo=(.9, -.3, 0))); ti = con(a, cadera=(0, -.070, .0), torso=(6, -16, -5), cabeza=(-4, -20, -5), mirada=(-8, 2), manoI=mano((-.480, 1.170, .030), (.25, .55, -.75), (-.30, .85, -.40), .9, polo=(.9, -.3, .3)), pieI=pie(-.02, .05, .060, 0, -14, 10)); so = con(ti, manoI=mano((-.480, 1.170, .010), (.25, .55, -.75), (-.30, .85, -.40), .05, polo=(.9, -.3, .3)), pieI=pie(-.02, 0, -.055, 0, -18)); re = con(a, cadera=(0, -.020, -.02), torso=(8, 0, 0), cabeza=(-8, 0, 6), parpadoD=.85, parpadoI=.85, boca=14, hombroD=(12, 0), hombroI=(12, 0))
    def su(p, t):
        p['feliz'] = np.array([ps(t, .90, .94)*(1 - ps(t, 1.30, 1.34))]); k = tramo(t, 1.0, 1.36, .06, .12); w = abs(math.sin(TAU*3.4*t)); mas(p, cadera=(0, .02*w*k, 0), torso=(-4*w*k, 0, 0), saco=(-7*campana(t, .94, .14), 0, 0)); p['saco_e'] = np.array([1 - .07*campana(t, .90, .10)])
    return claves([(0, a), (.22, at), (.29, con(at, cadera=(0, -.140, -.140))), (G_ROB, go), (.47, ag), (.54, ag), (.74, ti), (.82, so), (.96, re), (1.24, re), (T_ROB, a)], atraso=dict(manoI=0), ritmo=.6, suma=su)
class FxRobar:
    """Las monedas saltan del que fue robado, van con la mano y caen en el saco."""
    def __init__(s, e): s.e = e; s.x0 = None
    def __call__(s, t, W, pos):
        g = en_mano(s.e, 'I', W, pos, .13, .05); d = {}
        if t < G_ROB: s.x0 = None; return d
        for i in range(5):
            o = V(math.cos(i*2.4), math.sin(i*1.9), math.sin(i*2.4))*.055
            if t < .47: x = g + V(0, .02, .16*(1 - ps(t, G_ROB, .47))) + o*(1.8 - .8*ps(t, G_ROB, .47)); e_ = ps(t, G_ROB, G_ROB + .03)
            elif t < .80: x, e_ = g + o, 1
            else:
                if s.x0 is None: s.x0 = [g + V(math.cos(j*2.4), math.sin(j*1.9), math.sin(j*2.4))*.055 for j in range(5)]
                u = (t - .80 - .012*i)/.16
                if u >= 1: continue
                b = pos['SacoBoca'] + W['SacoBoca'] @ V(0, .08, .02); u = max(0, u); x = mz(s.x0[i], b, u) + Y1*(.22 + .05*i)*4*u*(1 - u); e_ = 1 - .3*u
            d[f'Moneda{i}'] = (x, eje_giro(V(math.sin(i), .4, math.cos(i)), 14*t + i), e_*.80)
        d.update(estallido(t, G_ROB, en_mano(s.e, 'I', W, pos, .24, .02), .55, .16)); d.update(brillo(t, .96, pos['SacoBoca'] + V(-.06, .22, .16), 0, 1.1)); d.update(brillo(t, 1.04, pos['SacoBoca'] + V(.10, .16, .20), 1, .8)); return d

T_VOL = .92
def _voltereta():
    """Mortal hacia atrás en el lugar."""
    a = P0(); ag = con(a, cadera=(0, -.165, .02), torso=(30, 0, 0), cabeza=(12, 0, 0), manoD=mano((.430, .700, -.060), (.1, .3, .9), (0, -.8, .4), 1), manoI=mano((-.430, .700, -.060), (.4, .3, .8), (0, -.8, .4), .7), orejaD=(-12, 8, 0), orejaI=(-12, 8, 0)); sp = con(a, raiz=(0, .16, 0), raiz_g=(-28, 0, 0), cadera=(0, .060, 0), torso=(-12, 0, 0), cabeza=(-14, 0, 0), manoD=mano((.460, 1.180, .250), (.2, .8, .5), (0, .8, .5), 1), manoI=mano((-.460, 1.180, .250), (.4, .6, .5), (0, .8, .5), .4), pieD=pie(0, -.02, 0, 40, 8, 20), pieI=pie(0, -.02, 0, 40, -8, 20))
    en = lambda g, y: con(a, raiz=(0, y, 0), raiz_g=(g, 0, 0), cadera=(0, .0, 0), giro=(24, 0, 0), torso=(34, 0, 0), cabeza=(26, 0, 0), suelta=1.0, manoD=mano((.330, .720, .330), (-.2, .6, .7), (-.6, -.3, .7), 1), manoI=mano((-.330, .720, .330), (.4, .6, .6), (.6, -.3, .7), .8), pieD=pie(.0, .230, .200, 0, 8, 10), pieI=pie(0, .230, .180, 0, -8, 10), orejaD=(-24, 0, 0), orejaI=(-24, 0, 0), parpadoD=.6, parpadoI=.6, forma=(0, 1, 0, 0, 0), cola_fuerza=.40)
    es = con(a, raiz=(0, .20, 0), raiz_g=(-340, 0, 0), cola_fuerza=.25, forma=(.3, .7, 0, 0, 0), torso=(6, 0, 0), cabeza=(-4, 0, 0), manoD=mano((.560, .960, .160), (.4, .8, .4), (.4, 0, .9), 1), manoI=mano((-.560, .960, .160), (.4, .8, .4), (-.4, 0, .9), .2), pieD=pie(.03, .0, .10, 0, 12, 16), pieI=pie(-.03, 0, .06, 0, -12, 16)); ca = con(a, raiz_g=(-360, 0, 0), cola_fuerza=.22, forma=(.7, .3, 0, 0, 0), cadera=(0, -.160, .0), torso=(26, 0, 0), cabeza=(6, 0, 0), manoD=mano((.470, .760, .240), (.2, .7, .7), (-.2, -.5, .8), 1), manoI=mano((-.460, .640, .280), (.6, .3, .6), (0, -.9, .4), .2), cenoD=8, cenoI=8)
    return claves([(0, a), (.15, ag), (.27, sp), (.38, en(-120, .62)), (.47, en(-215, .66)), (.58, es), (.66, ca), (T_VOL, con(a, raiz_g=(-360, 0, 0)))], atraso={k: 0 for k in ('cadera', 'giro', 'manoD', 'manoI')} | dict(cabeza=0))
def fx_voltereta(t, W, pos): d = polvo(t, .24, V(0, .05, 0), 2, .8); d.update(polvo(t, .655, V(0, .05, .05), 3, 1.0, base=2)); return d


# ------------------------------------------------------------------------------ recibir
T_IMP = .50
def _impacto():
    a = P0(); g = con(a, cadera=(0, -.060, -.110), giro=(-10, 8, 0), torso=(-10, 14, 6), cabeza=(-22, 12, 8), parpadoD=.92, parpadoI=.92, cenoD=-14, cenoI=-14, boca=18, manoD=mano((.500, .900, .180), (.35, .75, .50), (.20, -.20, .90), 1.0), manoI=mano((-.480, .960, .200), (.45, .65, .55), (-.30, .45, .80), .1), pieI=pie(-.02, 0, -.150, 8, -18), orejaD=(-10, 22, 0), orejaI=(-10, 22, 0), bigotes=-12)
    return claves([(0, a), (.07, g), (.15, con(g, cadera=(0, -.055, -.125))), (.32, con(a, cadera=(0, -.080, -.03), torso=(17, 0, 0), parpadoD=.5, parpadoI=.5)), (T_IMP, a)], ritmo=.4)
def monedas_de(n0, n, t0, c, sem, v=2.3, vy=4.6, dura=1.0): az = random.Random(sem); return [(f'Moneda{n0 + i}', Vuela(t0 + .01*i, V(az.uniform(-1, 1)*v, vy*az.uniform(.75, 1.15), az.uniform(-1, .7)*v), V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))*18, .020, .45, x=np.asarray(c, float) + V(az.uniform(-.08, .08), 0, az.uniform(-.08, .08)), piso_R=ry(az.uniform(0, 6))), t0 + dura) for i in range(n)]

T_FUE = 1.25
def _impacto_fuerte():
    """Sale para atrás, cae sentado sobre el saco, sacude la cabeza y se para."""
    a = P0(); g = con(a, cadera=(0, .060, -.200), giro=(-26, 6, 0), torso=(-8, 10, 0), cabeza=(-20, 6, 6), parpadoD=1, parpadoI=1, cenoD=-14, cenoI=-14, boca=24, manoD=mano((.540, .980, .330), (.4, .7, .5), (.3, .3, .9), 1), manoI=mano((-.540, .980, .330), (.4, .7, .5), (-.3, .3, .9), .0), pieD=pie(.04, .10, .02, 0, 12, -24), pieI=pie(-.04, .13, .04, 0, -12, -28), orejaD=(20, 10, 0), orejaI=(20, 10, 0), viento=-3)
    se = con(a, cadera=(0, -.360, -.300), giro=(-22, 0, 0), torso=(12, 0, 0), cabeza=(6, 0, 4), parpadoD=.9, parpadoI=.9, cenoD=-12, cenoI=-12, boca=10, manoD=mano((.500, .700, .020), (.2, .3, .9), (.2, -.8, -.2), 1), manoI=mano((-.500, .640, -.040), (.5, .2, .8), (-.2, -.9, -.1), .0), pieD=pie(.07, .015, .130, 0, 18, -36), pieI=pie(-.08, .015, .110, 0, -20, -40), orejaD=(-8, 24, 0), orejaI=(-8, 24, 0)); s2 = con(se, cadera=(0, -.330, -.300), torso=(18, 0, 0), cabeza=(12, 0, -4), parpadoD=.6, parpadoI=.6)
    le = con(a, cadera=(0, -.190, -.140), giro=(18, 0, 0), torso=(26, 0, 0), cabeza=(8, 0, 0), pieD=pie(.03, 0, .040, 0, 14), pieI=pie(-.03, 0, -.080, 24, -18), manoI=mano((-.360, .760, .330), (.55, .40, .45), (.2, -.7, .6), .4))
    def su(p, t): k = tramo(t, .52, .84, .06, .08); mas(p, cabeza=(0, 20*math.sin(TAU*5.5*t)*k, 0))
    return claves([(0, a), (.09, g), (.17, con(g, cadera=(0, .080, -.270), giro=(-34, 4, 0))), (.32, se), (.44, s2), (.82, s2), (1.00, le), (T_FUE, a)], ritmo=.4, suma=su)

class FxGolpe:
    """Chispazo del golpe y monedas que se le caen; si se sienta de golpe, polvo."""
    def __init__(s, n, t0, dura, sem, cae=None): s.L = monedas_de(0, n, t0, (-.30, 1.45, -.45), sem, 1.7, 4.4, dura); s.t0, s.cae = t0, cae
    def __call__(s, t, W, pos):
        d = monedas_salta(s.L, t); d.update(estallido(t, s.t0 - .045, V(.05, 1.18, .62), .75 + .25*(s.cae is not None), .17, .5))
        if s.cae is not None: d.update(polvo(t, s.cae, V(0, .06, -.42), 5, 1.15))
        return d

T_ATU = 1.80
def p_aturdido(t):
    """Se balancea con los ojos girando y estrellas alrededor."""
    T = T_ATU; w, v = seno(t, T), math.cos(TAU*t/T); p = con(P0(), cadera=(.050*w, -.095 - .014*math.cos(2*TAU*t/T), .020*v), giro=(6 + 3*v, 0, 7*w), torso=(15 + 6*v, 6*w, 9*w), cabeza=(10 + 9*v, 10*w, 15*seno(t, T, -.12)), parpadoD=.38, parpadoI=.14, cenoD=-10, cenoI=-6, cejaI=.03, boca=11 + 3*w, manoD=mano((.430, .665, .150), (.05, -.25, .96), (.05, -.96, .25), .92, polo=(.8, .1, -.8)), manoI=mano((-.420, .650, .160), (.60, .05, .80), (.05, -.97, .20), .25, polo=(.8, .1, -.8)), pieD=pie(.05, 0, .06, 0, 20), pieI=pie(-.06, 0, -.03, 0, -24), orejaD=(-4, 24, 0), orejaI=(-4, 26, 0), hombroD=(-8, 0), hombroI=(-8, 0))
    mas(p, mirada=(7.5*math.cos(TAU*2*t/T), 7.5*math.sin(TAU*2*t/T)), cola=(-6, 8*w, 4, t/T), respira=.3*seno(t, T/2)); return p
def fx_aturdido(t, W, pos):
    d = {}; c = pos['Cabeza'] + W['Cabeza'] @ V(0, .50, -.02)
    for i in range(3): a = TAU*(t/T_ATU + i/3); d[f'Estrella{i}'] = (c + V(math.cos(a)*.44, .05*math.sin(2*a) + .04, math.sin(a)*.40), ry(-2*a + 1.2) @ rz(.3*math.sin(3*a)), 1.0)
    for i in range(3): a = TAU*(t/T_ATU + i/3 + 1/6); d[f'Moneda{i}'] = (c + V(math.cos(a)*.44, -.05*math.sin(2*a) + .04, math.sin(a)*.40), ry(-3*a) @ rx(math.pi/2), .80)
    return d

T_VIC = 3.2
def _victoria():
    """Baile del botín: saltito, cadera para un lado y para el otro, daga en alto y lluvia de monedas."""
    a = P0(); ag = con(a, cadera=(0, -.150, 0), torso=(24, 0, 0), cabeza=(8, 0, 0), parpadoD=.5, parpadoI=.5); ba = dict(boca=15, parpadoD=.86, parpadoI=.86, cenoD=-6, cenoI=-6, orejaD=(0, -6, 0), orejaI=(0, -6, 0), forma=(0, 0, 1, 0, 0))
    sa = con(a, cadera=(0, .280, 0), torso=(-6, 0, 0), cabeza=(-10, 0, 0), manoD=mano((.420, 1.290, .170), (.20, .95, .20), (.10, .55, .80), 1.0, polo=(.9, -.4, 0)), manoI=mano((-.420, 1.260, .170), (.40, .80, .30), (.10, .90, .40), 1.0, polo=(.9, -.4, 0)), pieD=pie(.10, .300, .06, 0, 24, 24), pieI=pie(-.10, .330, .02, 0, -24, 34), **ba); ca = con(sa, cadera=(0, -.110, 0), torso=(12, 0, 0), cabeza=(2, 0, 0), pieD=pie(.07, 0, .06, 0, 20), pieI=pie(-.07, 0, .0, 0, -20), manoD=mano((.470, 1.020, .230), (.20, .90, .35), (-.1, .1, .95), 1.0), manoI=mano((-.470, 1.000, .230), (.4, .8, .4), (.1, .1, .95), 1.0))
    def su(p, t): mas(p, cadera=(0, .022*abs(math.sin(TAU*t/.48))*tramo(t, .62, 1.5), 0)); p['feliz'] = np.array([ps(t, .22, .27)*(1 - ps(t, 2.72, 2.77))])
    def paso_(sg, up): return con(a, cadera=(sg*.085, -.045, 0), giro=(3, -sg*6, -sg*11), torso=(4, sg*12, sg*15), cabeza=(-6, -sg*8, -sg*10), pieD=pie(.07, .0 if sg > 0 else .02, .04, 0 if sg > 0 else 38, 18), pieI=pie(-.07, .0 if sg < 0 else .02, .02, 0 if sg < 0 else 38, -18), manoD=mano((.500, 1.180 if up else .800, .170), (.30, .90, .20) if up else (.45, .60, .60), (.10, .45, .85) if up else (.2, -.4, .85), 1.0, polo=(.9, -.4, 0)), manoI=mano((-.500, .800 if up else 1.160, .170), (.4, .7, .5), (-.1, -.3, .9) if up else (.1, .9, .4), 1.0, polo=(.9, -.4, 0)), **ba)
    al = con(a, cadera=(0, .015, 0), torso=(-5, -8, 0), cabeza=(-12, 8, 6), manoD=mano((.440, 1.300, .140), (.10, .98, .10), (.10, .40, .90), 1.0, polo=(.9, -.4, 0)), manoI=mano((-.385, .745, .110), (.35, .62, -.55), (.80, -.42, .30), .85, polo=(1, .1, -.55)), **ba)
    return claves([(0, a), (.16, ag), (.32, sa), (.38, sa), (.52, ca), (.74, paso_(1, True)), (.98, paso_(-1, False)), (1.22, paso_(1, True)), (1.46, paso_(-1, False)), (1.64, ag), (1.86, al), (2.62, con(al, cadera=(0, .020, 0))), (T_VIC, a)], suma=su)
class FxVictoria:
    def __init__(s): s.L = [(n, v, t1 + .5) for n, v, t1 in monedas_de(0, 9, 1.80, (0, 2.05, .05), 21, 1.5, 3.8, 1.0)]
    def __call__(s, t, W, pos): d = monedas_salta(s.L, t); d.update(polvo(t, .50, V(0, .05, .05), 5, .9)); x = pos['Daga'] + W['Daga'] @ V(0, .0, 0); d.update(brillo(t, 1.98, x + V(.02, .62, .05), 0, 1.5, .5)); return d

T_MUE = 3.0
def _muerte():
    """Se le abre el saco: sale todo volando mientras gira, cae de espaldas, patalea y queda tieso con los ojos en equis."""
    a = P0(); g = con(a, cadera=(0, .040, -.120), giro=(-14, 0, 0), torso=(-14, 0, 0), cabeza=(-24, 0, 0), parpadoD=-.25, parpadoI=-.25, ojo=1.14, boca=26, manoD=mano((.560, 1.060, .150), (.3, .8, .5), (.4, .5, .7), .7), manoI=mano((-.560, 1.080, .150), (.4, .7, .5), (-.4, .6, .6), .0), pieD=pie(.03, .02, 0, 30, 12, 0), pieI=pie(-.03, .04, -.02, 30, -12, 0), orejaD=(16, 0, 0), orejaI=(16, 0, 0), saco=(-14, 0, 0))
    gi = con(g, raiz_g=(0, 250, 0), cadera=(0, .100, -.05), giro=(-4, 0, 9), torso=(2, 0, 8), cabeza=(-8, 0, 12), manoD=mano((.600, .960, .0), (.5, .5, .6), (.9, .1, .3), .3), manoI=mano((-.600, .960, .0), (.5, .5, .6), (-.9, .1, .3), .0), pieD=pie(.02, .02, .02, 44, 10), pieI=pie(-.02, .12, -.04, 20, -10, 30), forma=(0, 1, 0, 0, 0)); t2 = con(gi, raiz_g=(0, 385, 0), cadera=(.02, -.040, -.05), giro=(-10, 0, -8), torso=(-10, 0, -8), cabeza=(-12, 0, -14), parpadoD=.55, parpadoI=.3)
    cy = con(t2, raiz_g=(0, 360, 0), cadera=(0, -.180, -.180), giro=(-42, 0, 0), torso=(-10, 0, 0), cabeza=(-30, 0, 0), suelta=.5, parpadoD=1, parpadoI=1, pieD=pie(.05, .06, .06, 0, 12, -30), pieI=pie(-.05, .10, .10, 0, -12, -34), manoD=mano((.560, 1.120, .100), (.4, .7, .5), (.4, .8, .4), .1), manoI=mano((-.560, 1.120, .100), (.4, .7, .5), (-.4, .8, .4), .0))
    pi = lambda k, s_: dict(pieD=pie(.05, .02 + .05*k, .10 + .08*s_, 0, 14, -10 + 20*s_, 0, 1.0), pieI=pie(-.05, .03 + .05*k, .10 - .08*s_, 0, -14, -10 - 20*s_, 0, 1.0))
    su_ = con(a, raiz_g=(0, 360, 0), cadera=(0, -.330, -.260), giro=(-84, 0, 0), torso=(-6, 0, 0), cabeza=(6, 34, -26), suelta=1.0, parpadoD=1.0, parpadoI=1.0, equis=1.0, boca=20, cola_fuerza=.03, luz=.55, saco=(-30, 0, 0), saco_e=.80, orejaD=(-16, 26, 0), orejaI=(-16, 26, 0), manoD=mano((.580, .950, .060), (.3, .2, .9), (.85, .3, .2), .1, polo=(.5, -.6, -.5)), manoI=mano((-.580, .950, .060), (.3, .2, .9), (-.85, .3, .2), .0, polo=(.5, -.6, -.5)), **pi(0, 0))
    def su(p, t):
        k = tramo(t, 1.30, 1.95, .05, .10); w = math.sin(TAU*6.5*t); p['pieD'] = p['pieD'] + np.array([0, 0, .05*w*k, 0, 0, 16*w*k, 0, 0]); p['pieI'] = p['pieI'] + np.array([0, 0, -.05*w*k, 0, 0, -16*w*k, 0, 0]); p['luz'] = p['luz']*(1 if t < 1.3 else .75 + .25*math.sin(TAU*7*t)*math.sin(TAU*2.3*t))
        if 2.12 < t < 2.36: k = campana(t, 2.24, .12); p['pieD'] = p['pieD'] + np.array([0, .02*k, 0, 0, 0, -22*k, 0, 0])
        p['equis'] = np.array([ps(t, 1.02, 1.08)])
    fin = con(su_, cadera=(0, -.345, -.265), cola_fuerza=.0, luz=.22, boca=16, pieD=pie(.07, -.02, .05, 0, 26, 8, 0, 1.0), pieI=pie(-.07, -.02, .03, 0, -28, 12, 0, 1.0)); reb = con(su_, cadera=(0, -.265, -.265), giro=(-76, 0, 0), **pi(1, .4))
    return claves([(0, a), (.09, g), (.18, g), (.42, gi), (.62, t2), (.80, cy), (.98, su_), (1.09, reb), (1.20, su_), (1.95, su_), (2.40, fin), (T_MUE, fin)], ritmo=.3, suma=su)
def acostado(eje, g): """Giro que deja una pieza tirada en el piso: eje = (largo, lado que mira arriba); g = hacia dónde apunta."""; return M_(V(math.sin(g), 0, math.cos(g)), Y1) @ M_(*eje).T
BOTIN_V = dict(Pescado=((-1.5, 5.6, 1.1), (7, 2, -5), .066, 5.6), Hueso=((1.8, 5.0, 1.0), (-6, 3, 8), .046, 1.0), Ovillo=((.6, 4.6, 2.0), (9, 0, -4), .125, 0), Queso=((-.7, 5.2, 1.9), (5, 6, 3), .064, 4.4), Copa=((1.9, 6.0, .2), (-8, 2, 6), .086, 2.3))
class FxMuerte:
    def __init__(s, e):
        s.e = e; s.t0 = .16; s.v = {}; s.L = monedas_de(0, 9, .15, (-.30, 1.45, -.50), 33, 2.2, 5.6, 9.0); s.d = None
    def __call__(s, t, W, pos):
        d = monedas_salta(s.L, t); d.update(estallido(t, .05, V(.05, 1.25, .62), .95, .20))
        if t < s.t0: s.v = {}; s.d = None; return d
        for n, (v, w, r, g) in BOTIN_V.items():
            if n not in s.v: s.v[n] = Vuela(t, V(*v), V(*w), r, .40, piso_R=acostado(s.e.R.EJES_BOTIN[n], g) if n in s.e.R.EJES_BOTIN else None)
            x, R = s.v[n](t, pos[n], W[n]); d[n] = (x, R, 1.0)
        if t > .50:                                               # la daga se le escapa de la mano
            if s.d is None: s.d = Vuela(t, V(1.25, 3.3, .35), V(3, 5, -9), .055, .22, piso_R=acostado(s.e.R.EJES_BOTIN['Daga'], .9))
            x, R = s.d(t, pos['Daga'], W['Daga']); d['Daga'] = (x, R, 1.0)
        d.update(polvo(t, .96, V(0, .06, -.45), 5, 1.2)); return d
FIN_MUERTE = {}
T_DER = 2.4
def p_derrotado(t):
    """Tirado, apenas respira; un pie le salta solo."""
    p = FIN_MUERTE['pose'](T_MUE - 1e-4); b = aire(t, T_DER); k = campana(t, 1.5, .10); mas(p, respira=b*.8, boca=3*b, pieI=(0, .02*k, 0, 0, 0, -20*k, 0, 0)); p['luz'] = np.array([.22 + .05*seno(t, .8)*seno(t, T_DER)]); return p
def fx_derrotado(t, W, pos): return FIN_MUERTE['fx']


# ------------------------------------------------------------------------------ estelas: salen del recorrido de verdad de la hoja y del saco
ESTELAS = {}
def estela(m, e, ine, nom, f, t0, t1, bordes, K, ancho, mat='Tajo', dura=.13, hueco=-.10):
    """Corre el clip, junta por dónde pasó la punta entre t0 y t1 y modela una medialuna partida en K piezas. bordes(W, pos) -> (filo, adentro)."""
    ine.reinicia(); dt = 1/240; pts = []
    for i in range(240): ine.paso(f(0.0), dt)
    for i in range(int(round(t1/dt)) + 1):
        o, W, pos = ine.paso(f(i*dt), dt)
        if i*dt >= t0 - 1e-6: pts.append((i*dt, *(q.copy() for q in bordes(W, pos))))
    S = np.concatenate([[0], np.cumsum([np.linalg.norm(b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])])]); S /= S[-1]; tt = np.array([q[0] for q in pts]); A = np.array([q[1] for q in pts]); B = np.array([q[2] for q in pts])
    en = lambda M, u: np.array([np.interp(u, S, M[:, k]) for k in range(3)]); pf = lambda u: max(.03, math.sin(math.pi*min(1, u**.80))**.75); L = []
    for i in range(K):
        u0, u1 = max(0, (i + hueco*.5)/K), min(1, (i + 1 - hueco*.5)/K); us = np.linspace(u0, u1, 5); c = mz(en(A, (u0 + u1)/2), en(B, (u0 + u1)/2), .30); n = f'{nom}{i}'; m.pieza(n, c, 'Raton_Ladron', .002)
        for an, gr, mt, col in ((1.0, .011, mat, V(1, 1, 1)), (.30, .019, 'Brillo', V(1, 1, 1))):
            sec = []
            for u in us:
                p, q = en(A, u), en(B, u); d = uni(en(A, min(1, u + .02)) - en(A, max(0, u - .02))); ad = uni(q - p - d*np.dot(q - p, d)); nn = np.cross(d, ad); w = np.linalg.norm(q - p)*ancho*pf(u)*an; sec.append(np.array([p - ad*.02*pf(u), p + ad*w*.30 + nn*gr*pf(u), p + ad*w, p + ad*w*.30 - nn*gr*pf(u)]))
            m.loft(sec, col, mt, jit=0, jit_p=0)
        L.append((n, c, float(np.interp((u0 + u1)/2, S, tt)), float(np.interp(u1, S, tt))))
    def fx(t):
        d = {}
        for n, c, tm, tf in L:
            u = (t - tm)/(tf - tm + dura)
            if 0 < u < 1: d[n] = (c, I3, min(1, (t - tm)/.018 + .3)*(1 - max(0, (t - tf - .015)/(dura - .015))**1.5))
        return d
    ESTELAS[nom] = fx
def fx_tajo(t, W, pos): return {**ESTELAS['EstelaA'](t), **ESTELAS['EstelaB'](t), **estallido(t, G_TA1, V(-.02, .98, 1.02), .50, .13, .1), **estallido(t, G_TA2 + .01, V(.05, 1.10, 1.0), .55, .13, .7)}
def fx_giro(t, W, pos):
    d = ESTELAS['Vuelta'](t); d.update(polvo(t, .44, V(0, .06, 0), 5, 1.5, .50, abre=.55))
    if .95 < t < 1.40:
        c = pos['Cabeza'] + W['Cabeza'] @ V(0, .48, -.02); k = tramo(t, .95, 1.40, .10, .10)
        for i in range(3): a = TAU*(t*.9 + i/3); d[f'Estrella{i}'] = (c + V(math.cos(a)*.42, .04*math.sin(2*a), math.sin(a)*.38), ry(-2*a), .85*k)
    return d

def estelas(m, e, ine):
    ta = _tajo(); filo = lambda W, pos: (hoja(W, pos, e, .585), hoja(W, pos, e, .16)); estela(m, e, ine, 'EstelaA', ta, .262, .372, filo, 8, .52, dura=.15); estela(m, e, ine, 'EstelaB', ta, .545, .690, filo, 8, .52, dura=.15)
    def saco_(W, pos): c = pos['SacoFondo']; o = uni(V(c[0], 0, c[2])); h = V(c[0], .92, c[2]); return h + o*.62, h + o*.18
    estela(m, e, ine, 'Vuelta', _girar(), .40, .82, saco_, 12, .46, dura=.18)

def clips(e):
    """(nombre, segundos, pose, efectos, cuadros por segundo)"""
    mu = _muerte(); FIN_MUERTE['pose'] = mu
    return [('Idle_loop', T_IDLE, p_idle), ('Vigilar_loop', T_VIG, p_vigilar), ('Caminar_loop', T_CAM, p_caminar, None, 60), ('Correr_loop', T_COR, p_correr, None, 60), ('Acechar_loop', T_ACE, p_acechar),
            ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa), ('Olfatear', T_OLF, _olfatear()), ('Frotar_manos', T_FRO, _frotar()), ('Contar_moneda', T_CON, _moneda(), FxMoneda(e)), ('Limpiar_bigotes', T_LIM, _limpiar()), ('Risa', T_RIS, _risa()),
            ('Punalada', T_PUN, _punalada(), FxPunta(e), 60), ('Tajo_doble', T_TAJ, _tajo(), fx_tajo, 60), ('Giro_de_saco', T_GIR, _girar(), fx_giro, 60), ('Trampa', T_TRA, _trampa(), FxTrampa(e)), ('Robar', T_ROB, _robar(), FxRobar(e), 60), ('Bomba_de_humo', T_BOM, _bomba(), FxBomba(e)), ('Aparecer', T_APA, _aparecer(), fx_aparecer),
            ('Voltereta', T_VOL, _voltereta(), fx_voltereta, 60), ('Impacto', T_IMP, _impacto(), FxGolpe(2, .05, .40, 12)), ('Impacto_fuerte', T_FUE, _impacto_fuerte(), FxGolpe(5, .07, 1.0, 14, .31)), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido), ('Victoria', T_VIC, _victoria(), FxVictoria()), ('Muerte', T_MUE, mu, FxMuerte(e)), ('Derrotado_loop', T_DER, p_derrotado, fx_derrotado)]

def animar(m, R, escala, solo=None):
    if solo and 'Giro_de_saco' in solo and 'Tajo_doble' not in solo: solo = [*solo, 'Tajo_doble']
    e = Esqueleto(m, R); e.guardar_funda(con(P0(), manoD=FUNDA)); ine = Inercia(e)
    if solo is None or {'Tajo_doble', 'Giro_de_saco'} & set(solo): estelas(m, e, ine); e = Esqueleto(m, R); e.guardar_funda(con(P0(), manoD=FUNDA)); ine = Inercia(e)
    quieto = None
    for n, T, f, *r in clips(e):
        if solo is not None and n not in solo and not (n == 'Muerte' and 'Derrotado_loop' in solo): continue
        fx = r[0] if r else None; z = hornear(m, e, ine, n, T, f, r[1] if len(r) > 1 else 30, fx, escala, sigue=n == 'Derrotado_loop', llega=quieto if n not in ('Muerte', 'Bomba_de_humo') and not n.endswith('_loop') else None)
        if n == 'Idle_loop': quieto = z[0]
        if n == 'Muerte': FIN_MUERTE['fx'] = {}; FIN_MUERTE['fx'].update(fx(T, *ine.ultimo))
    return e
