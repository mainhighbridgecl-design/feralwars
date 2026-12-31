"""Animaciones del Rottweiler jugable: lo de todo el rato (quieto, en guardia, caminar, correr, saltar, montar). El esqueleto está en rottweiler_huesos.py; los golpes y las
habilidades del Berserker, en rottweiler_pelea.py; lo que siente y hace cuando nadie lo mira, en rottweiler_gestos.py.

Quién es: el herrero de los perros. Pesa, y se nota: no salta de contento ni trota, pisa. No se apura nunca. Mira fijo, avisa una vez y, si no le hacen caso, pega como en el yunque:
levanta, espera y baja con todo. El fuelle de la espalda respira con él y las brasas del pelo dicen cuánta Furia lleva. Corre como toro, con los cuernos por delante.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (un hacha al hombro y la otra de bastón), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia_libre.
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
import rottweiler_huesos as H
from rottweiler_huesos import *
from rottweiler_copias import copia, COPIAS
from raton_ladron_clips import pie_ciclo, aire, parpadeo
CL = copia('maine_coon_clips', maine_coon_huesos=H)                                                                     # del Maine Coon, solo el oficio: agarrar, hornear
E_, _FI, mm, palma, puño, en_cab, en_hoja, palma_c, junta, fijo, nace, espejo_ = (getattr(CL, n) for n in ('E_', '_FI', 'mm', 'palma', 'puño', 'en_cab', 'en_hoja', 'palma_c', 'junta', 'fijo', 'nace', 'espejo_'))
CL.HOM = {'D': V(.429, 1.262, -.02), 'I': V(-.429, 1.262, -.02)}
def _filo(d1, a, filo): f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); return math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f)))
def HI(Q, eje, filo, d=None, polo=(1.0, -.5, -.5), **k):
    """El hacha de la derecha: el punto del mango en Q, la cabeza hacia eje y el filo hacia filo. Por detrás del filo está el martillo."""
    r = CL.espada(Q, eje, None, d=d, polo=polo, **k); r['rueda'] = _filo(np.array(r['manoI'][6:9], float), uni(np.array(eje, float)), filo); r.pop('dosm', None); return r
def HD(Q, eje, filo, d=None, polo=(1.0, -.5, -.5), w='R', ug=0.0):
    """La otra, en la mano izquierda: lo mismo."""
    e = E_['e']; a = uni(np.array(eje, float)); Q = np.array(Q, float) + a*ug; dd = CL._dedos('D', Q, a, d); RM = M_(a, cruz(dd, a)) @ e.ma['D']['M'].T; return dict(manoD=mano(Q - RM @ e.agarre['D'], a, dd, 1.0, w, polo), rueda2=_filo(dd, a, filo), desliza2=-ug)
espejo3 = lambda v: (-v[0], v[1], v[2])
def DOS(Q, eje, filo, d=None, **k): return {**HI(Q, eje, filo, d=d, **k), **HD(espejo3(Q), espejo3(eje), espejo3(filo), d=None if d is None else (-d[0], d[1], d[2]), **k)}      # las dos en espejo
def _largo(h, s): return lambda Q, eje, filo, d=None, **k: h(np.array(Q, float) + s*uni(np.array(eje, float)), eje, filo, d=d, **{'ug': -s, **k})
HIL, HDL = _largo(HI, .17), _largo(HD, .17)                                                                              # para pegar: la mano se corre hasta la punta del mango. Alcanza más, y lo que sobra no se le mete en el brazo
def DOSL(Q, eje, filo, d=None, **k): return {**HIL(Q, eje, filo, d=d, **k), **HDL(espejo3(Q), espejo3(eje), espejo3(filo), d=None if d is None else (-d[0], d[1], d[2]), **k)}
def en_hacha2(W, pos, u, x=0.0): e = E_['e']; return pos['Hacha2'] + W['Hacha2'] @ (e.ma['D']['s']*u + e.ma['D']['d']*x)
LEJOS = (.62, .32)                                              # del puño al medio del filo: (a lo largo del mango, hacia el filo)
def filoI(W, pos): return en_hoja(W, pos, *LEJOS)
def filoD(W, pos): return en_hacha2(W, pos, *LEJOS)
S_ = lambda t, T, f=0.0: math.sin(TAU*(t/T + f))
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)

# ------------------------------------------------------------------------------ las caras
SERIO = dict(boca=0, sonrie=(-.3, -.3), grune=(0, 0), parpadoD=.31, parpadoI=.33, cenoD=15, cenoI=16, cejaD=0, cejaI=0)
AVISA = dict(boca=0, sonrie=(-.2, -.2), grune=(1.0, .7), parpadoD=.44, parpadoI=.42, cenoD=27, cenoI=25, gola=.35)
APRIETA = dict(boca=4, sonrie=(-.2, -.2), grune=(.9, .9), parpadoD=.46, parpadoI=.46, cenoD=28, cenoI=28, gola=.30)
RUGE = dict(boca=22, sonrie=(.1, .1), grune=(1.0, 1.0), parpadoD=.40, parpadoI=.40, cenoD=28, cenoI=28, gola=.55)
DUELE = dict(boca=9, sonrie=(-1.0, -1.0), grune=(0, 0), parpadoD=.02, parpadoI=.04, cenoD=-12, cenoI=-14, cejaD=.05, cejaI=.05, pupila=.40)
RIE = dict(boca=15, sonrie=(1.35, 1.35), grune=(0, 0), parpB=(1, 1), feliz=1.0, cenoD=-6, cenoI=-6, cejaD=.05, cejaI=.05, lengua=(.25, .1))
TIBIO = dict(boca=0, sonrie=(.35, .20), grune=(0, 0), parpadoD=.34, parpadoI=.34, cenoD=3, cenoI=3, parpB=(.25, .25))   # lo más cerca que está de sonreír

# ------------------------------------------------------------------------------ los reposos
SUELTA_D = mano((.735, .770, .150), (-.30, .30, .90), (.10, -.98, .18), .55, 'T', polo=(1.0, -.3, -.6)); SUELTA = mano((-.735, .770, .150), (.30, .30, .90), (-.10, -.98, .18), .55, 'T', polo=(1.0, -.3, -.6))
BASE = dict(cadera=(0, -.018, 0), giro=(3, 5, 0), torso=(2, 3, -1), cabeza=(3, -4, 2), lengua=(0, 0), parpB=(0, 0), respira=.4, pieD=PZ(.090, .060, 20), pieI=PZ(-.090, -.030, -28), manoD=SUELTA_D, manoI=SUELTA, **SERIO, **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'lengua', 'parpB', 'grune')})
con_, mas, claves_ = posturas(BASE, AT, arco=('manoD', 'manoI'))
def con(b=None, **k): return con_(b, **k)
def claves(K, **kw): return claves_(K, **kw)
CL.con, CL.mas, CL.claves = con, mas, claves
def al_torso(p):
    """La misma postura, con las manos pedidas respecto del pecho: así, entre una y otra, el brazo gira alrededor del hombro aunque él se agache. Pedidas respecto del suelo, se encogía justo en el golpe."""
    e = E_['e']; q = {k: np.array(v, float).copy() for k, v in p.items()}; o, W, X = e.resolver({k: v.copy() for k, v in q.items()}); T, x, P = W['Torso'], X['Torso'], e.P['Torso']; R0, r0 = W[e.raiz], X[e.raiz]
    for l in 'DI':
        m = q['mano' + l]
        if m[12] > .99: m[:3] = P + T.T @ (r0 + R0 @ m[:3] - x); m[3:6] = T.T @ R0 @ m[3:6]; m[6:9] = T.T @ R0 @ m[6:9]; m[10:13] = (1, 0, 0)
    return q
HOMBRO_I = dict(Q=(-.720, 1.030, .270), eje=(-.30, .66, -.68), filo=(-.86, -.30, .30), d=(.55, .10, .80), polo=(1.0, -.5, -.5))      # una al hombro…
BASTON = dict(Q=(.830, .876, .270), eje=(.10, -1, .06), filo=(.62, 0, .80), d=(-.55, -.05, .85), polo=(1.0, -.3, -.6))              # …y la otra de bastón
def QI(**k): return con(**{**HI(**HOMBRO_I), **HD(**BASTON), **k})
T_IDLE = 6.0
def p_idle(t):
    """No está posando: está esperando que te vayas. Respira hondo, con el fuelle; mira para un lado y para el otro sin apuro; y resopla. Golpea dos veces el piso con el hacha: ¿y?"""
    T = T_IDLE; b = aire(t, T/2, .46); s = S_(t, T); par = parpadeo(t, 1.18, 3.02, 5.30); k = campana(t, 3.42, .16) + campana(t, 3.80, .16); bu = campana(t, 2.72, .22); p = QI()
    gi = curva([(0, 0), (.45, 0), (1.05, 17), (1.95, 18), (2.65, -20), (3.30, -21), (4.35, -8), (5.1, 0), (6.0, 0)], t); ml = curva([(0, 0), (.55, 0), (.80, 9), (1.9, 6), (2.2, -11), (3.2, -7), (4.2, 0), (6.0, 0)], t)
    mas(p, cadera=(.010*s, .010*b - .004, 0), giro=(0, .8*s, .5*s), torso=(-2.4*b + 1.0, gi*.12, -.6*s), cabeza=(-1.2*b + 3.0*bu, gi, -.05*gi), respira=1.5*b - .3 + .8*bu, fuelle=.16*b - .20*bu, mirada=(ml, 0), parpadoD=.66*par + .10*bu, parpadoI=.64*par + .10*bu, cenoD=5*bu + 3*k, cenoI=5*bu + 3*k, nariz=-5*bu, grune=(.22*bu, .15*bu), manoI=mm(.004*s, .010*b, 0), manoD=mm(0, .045*k, 0),
        gola=.03*b, orejaD=(-9*campana(t, 1.45, .13), 0, 0), orejaI=(-10*campana(t, 4.75, .14), 0, 0), cola=(1.5*b, 5*s + 3*S_(t, T/2, .1), 10*campana(t, 4.95, .30) - 8*campana(t, .9, .30)), hombroD=(4*b, 0), hombroI=(4*b, 0)); return p
def fx_idle(t, W, pos): return bufido(t, 2.66, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0)
T_GUA = 1.60
G_I = dict(Q=(-.690, 1.250, .180), eje=(-.34, .90, .08), filo=(-.35, -.25, 1), d=(.25, .25, .90), polo=(1.0, -.4, -.5)); G_D = dict(Q=(.640, 1.010, .440), eje=(.26, .80, .54), filo=(.15, -.55, .85), d=(-.35, -.10, .90), polo=(1.0, -.4, -.5))
def GU(**k): return con(**{**dict(cadera=(0, -.125, .020), giro=(8, -12, 0), torso=(10, -5, 0), cabeza=(-2, 13, 0), pieD=PZ(.120, .190, 22), pieI=PZ(-.150, -.190, -44, talon=8), furia=.28, fuelle=1.20, orejaD=(-6, 0, 0), orejaI=(-6, 0, 0), cola=(6, 0, 0)), **{**SERIO, 'grune': (.55, .30), 'cenoD': 23, 'cenoI': 22, 'parpadoD': .42, 'parpadoI': .40, 'gola': .20}, **HI(**G_I), **HD(**G_D), **k})
def p_guardia(t):
    """Avisa una vez. El fuelle trabaja, las brasas laten y las hachas esperan, una arriba y otra adelante."""
    T = T_GUA; a = TAU*t/T; w, c = math.sin(a), math.cos(a); b = .5 - .5*c; p = GU(); mas(p, cadera=(.014*w, -.016*b, 0), giro=(0, 1.4*w, .8*w), torso=(1.6*b, .8*w, 0), cabeza=(-1.0*b, -1.0*w, .6*w), respira=1.8*b, fuelle=.22*b, furia=.12*b, gola=.05*b, manoI=mm(.006*w, .016*b, .006*c), manoD=mm(-.006*w, -.014*b, -.006*c), parpadoD=.5*campana(t, 1.12, .07), parpadoI=.5*campana(t, 1.12, .07), cola=(1.5*b, 5*w, 6*math.sin(a - 1)), nariz=-1.5*b); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)
def QL(**k): return con(**k)
def p_libre(t):
    """Sin hachas: los puños caídos a los lados, como si todavía le pesaran."""
    p = p_idle(t); q = QL(); b = aire(t, T_IDLE/2, .46); s = S_(t, T_IDLE); k = campana(t, 3.42, .16) + campana(t, 3.80, .16)
    for a in ('manoD', 'manoI'): p[a] = q[a].copy()
    mas(p, manoD=mm(.006*s, .010*b, .008*s), manoI=mm(-.006*s, .010*b, -.008*s), pieD=(0, 0, 0, 0, 0, 0, -9*k, 0)); return p          # en vez del hacha, golpea con la pata
def GL(**k): return con(GU(), **{**dict(manoD=puño('D', (.300, 1.130, .560), (-.35, .92, .10), (-.30, .10, .95), polo=(1.0, -.5, -.3)), manoI=puño('I', (-.330, 1.230, .400), (.40, .90, .05), (.30, .15, .95), polo=(1.0, -.5, -.4))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; w = math.sin(a); b = .5 - .5*math.cos(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI'): p[k] = q[k]
    mas(p, manoD=mm(.006*w, .012*b, .008*w), manoI=mm(.006*w, .012*b, -.008*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ lo que suelta: chispas, polvo, resoplidos
def chispitas(t, t0, c, hacia=(0, 1, 0), n=10, v=2.6, dura=.42, base=0, abre=.9, tam=1.0, sem=1):
    """Chispas de fierro: salen rápido, caen y rebotan apagándose. hacia: para dónde sale el chorro."""
    d = {}; az = random.Random(sem*31 + base); h = uni(np.array(hacia, float)); G = 7.5
    for i in range(n):
        e = uni(h + V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))*abre*.55); ve = v*az.uniform(.45, 1.15); T = dura*az.uniform(.6, 1.15); u = t - t0
        if 0 < u < T: x = np.asarray(c, float) + e*ve*u - Y1*.5*G*u*u; vv = e*ve - Y1*G*u; x[1] = max(.012, x[1]); k = min(1, u/.02)*(1 - (u/T)**2.2); d[f'Chi{base + i}'] = (x, lleva(Y1, uni(vv)), (tam*k, tam*k*min(2.4, .6 + np.linalg.norm(vv)*.45), tam*k))
    return d
def polvareda(t, t0, c, n=6, r=1.0, dura=.55, base=0, abre=.45):
    d = {}; az = random.Random(7 + base)
    for i in range(n):
        a = TAU*(i + az.uniform(-.3, .3))/n; u = (t - t0 - az.uniform(0, .04))/(dura*az.uniform(.8, 1.15))
        if 0 < u < 1: ab = 1 - (1 - u)**3; d[f'Polvo{base + i}'] = (np.asarray(c, float) + V(math.cos(a)*abre*ab, .04 + .16*u*az.uniform(.5, 1.3), math.sin(a)*abre*ab)*r, ry(i + u), r*(1 - (1 - min(1, u*4))**2)*(1 - max(0, (u - .35)/.65)**1.4)*az.uniform(.75, 1.15)*V(1, .72, 1))
    return d
def bufido(t, t0, c, hacia, base=0, n=3):
    """El resoplido: dos chorros por la nariz, y una que otra chispa."""
    d = {}; h = uni(np.asarray(hacia, float)*V(1, .3, 1) - Y1*.35); s = uni(cruz(Y1, h))
    for i in range(n*2):
        sg = 1 if i % 2 else -1; u = (t - t0 - .05*(i//2))/.50
        if 0 < u < 1: d[f'Bufido{base + i}'] = (np.asarray(c, float) + (h*.34*(1 - (1 - u)**2) + s*sg*(.05 + .12*u) + Y1*.10*u*u), ry(i), (.5 + 1.0*u)*(1 - (1 - min(1, u*5))**2)*(1 - u)**.8*.8)
    return junta(d, chispitas(t, t0 + .03, c, h, 4, 1.0, .40, 22, .5, .7, 5)) if n > 1 else d
def onda(t, t0, c, i=0, r=1.4, dura=.45):
    """El piso que se calienta alrededor: un anillo de lajas al rojo que se abre y se apaga."""
    u = (t - t0)/dura; k = 1 - (1 - u)**2.4 if 0 < u < 1 else 0; return {f'Onda{i}': (np.asarray(c, float) - Y1*.03*max(0, (u - .6)/.4), ry(.10*u), (r*k + .05, 1.0*(1 - u)**.7, r*k + .05))} if 0 < u < 1 else {}
_RAS = {}
def _rastro(clave, f, t0, t1, l, n):
    """Por dónde pasa el medio del filo entre t0 y t1 y hacia dónde queda la mano: se mide una vez, con la postura sola."""
    if clave not in _RAS:
        e = E_['e']; A, O = [], []
        for t in np.linspace(t0, t1, n): o, W, pos = e.resolver(f(float(t))); q = (filoI if l == 'I' else filoD)(W, pos); A.append(q); O.append(q - pos['Mano' + l])
        A = np.array(A); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); _RAS[clave] = (np.linspace(t0, t1, n), s + np.arange(n)*1e-6, A, np.array(O))
    return _RAS[clave]
def tajo(t, clave, f, t0, t1, l='I', i=0, ancho=.50, cola=1.5, dura=.20):
    """El rastro del filo: nueve escamas al rojo que lo siguen por donde pasa; la primera casi blanca y la última apagándose. Cuando el golpe termina, se enfrían desde la cola."""
    if not t0 < t < t1 + dura: return {}
    T, S, A, O = _rastro(clave, f, t0, t1, l, max(13, int((t1 - t0)*180))); s1 = float(np.interp(min(t, t1), T, S)); N = 9; La = min(cola, S[-1]); D = La/N; d = {}; at = lambda M, s: np.array([np.interp(s, S, M[:, k]) for k in range(3)]); v = max(0, (t - t1)/dura)
    for j in range(N):
        s = s1 - (j + .45)*D
        if s < 0: continue
        x = at(A, s); h = .06; tg = at(A, min(S[-1], s + h)) - at(A, max(0, s - h))
        if np.linalg.norm(tg) < 1e-4: continue
        tg = uni(tg); o = at(O, s); o = o - tg*np.dot(o, tg)
        if np.linalg.norm(o) < 1e-3: continue
        o = uni(o); u = (j + .7)/N; pf = math.sin(math.pi*min(1, u**.62*.97))**.8; ap = max(0, 1 - v*(1 + 1.3*j/N))**1.3; w = ancho*(.25 + .75*pf)*ap
        if w > .012: d[f'Escama{i}_{j}'] = (x + o*(.42*w + .05*v), M_(tg, o), (D*1.30*(1 - .15*v), w, .55 + .45*ap))
    return d
def con_tajos(nombre, f, fx, *L):
    """Le agrega a un clip los rastros de sus filos. L: (desde, hasta, mano[, cuál, ancho, largo])."""
    return lambda t, W, pos: junta(fx(t, W, pos) if fx else {}, *(tajo(t, (nombre, k), f, *q) for k, q in enumerate(L)))
def grietas(t, t0, c, dura=.95, r=1.0):
    u = (t - t0)/dura; return {f'Grieta{i}': (np.asarray(c, float) + Y1*.012, I3, (r*min(1, u*9), max(.05, .55*(1 - u)), r*min(1, u*9))) for i in range(5)} if 0 < u < 1 else {}
def piedras(t, t0, c, n=8, v=2.4, base=0, dura=.6):
    d = {}; az = random.Random(3 + base)
    for i in range(n):
        a = TAU*(i + az.uniform(-.3, .3))/n; e = V(math.cos(a)*.55, 1, math.sin(a)*.55); u = t - t0; T = dura*az.uniform(.8, 1.2)
        if 0 < u < T: x = np.asarray(c, float) + V(math.cos(a), 0, math.sin(a))*.22 + e*v*az.uniform(.6, 1.0)*u - Y1*.5*9.5*u*u; x[1] = max(.02, x[1]); d[f'Piedra{base + i}'] = (x, eje_giro(uni(V(.3, 1, .5)), 9*u + i), min(1, u/.03)*(1 - max(0, (u/T - .6)/.4)))
    return d
def destello(t, t0, c, i=0, e=1.0, dura=.16, mira=(0, 0, 1)):
    u = (t - t0)/dura; return {f'Destello{i}': (np.asarray(c, float), lleva(Z_, uni(np.asarray(mira, float))) @ rz(.5*i + .6*u), e*(1 - (1 - min(1, u*3.2))**2)*(1 - max(0, (u - .32)/.68)**1.4))} if 0 < u < 1 else {}
def pega(t, t0, c, i=0, k=1.0, sem=1, hacia=(0, 1, .4)):
    """Un golpe de fierro: el destello y el chorro de chispas."""
    return junta(destello(t, t0, c, i % 2, .62*k, .14), chispitas(t, t0, c, hacia, 11, 3.0*k, .42, 11*(i % 2), .9, k, sem))
def pisa(t, t0, c, k=1.0, i=0):
    """Algo pesado que llega al suelo: polvo, piedras, la onda y la grieta al rojo."""
    c = np.asarray(c, float)*V(1, 0, 1) + V(0, .02, 0); return junta(polvareda(t, t0, c, 8, k, .60, 0, .55), piedras(t, t0, c, 9, 2.5*k), onda(t, t0, c + Y1*.03, i, 1.5*k), grietas(t, t0, c, 1.0, k))

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .96, .366                                                                                                # la misma velocidad que todos, 1,0 bloque por segundo, con pasos más largos y más lentos
T_COR, A_COR = .58, .385                                                                                                # y 3,0
def _pasos(p, u, A, alto, apoyo, talon, puntas, x, gi, lanza): p['pieD'][:] = pie_ciclo(u, A, alto, apoyo, talon, puntas, x, gi, lanza); p['pieI'][:] = pie_ciclo(u + .5, A, alto, apoyo, talon, puntas, -x, -gi, lanza)
def camina(t, **k):
    """Cae sobre cada pierna: el peso va de un lado a otro y los hombros le responden."""
    T = T_CAM; u = t/T; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); go = max(0, math.cos(2*a - .55))**3; p = con(**{**dict(cadera=(0, -.040, 0), giro=(3, 0, 0), torso=(3, 0, 0), cabeza=(2, 0, 0)), **k}); _pasos(p, u, A_CAM, .100, .60, 26, 0, .030, 12, 14)
    mas(p, cadera=(.042*st, .024*h - .014*go, 0), giro=(0, -7*c, 5.0*st), torso=(.8*h + 1.2*go, 10*c, -7.0*st), cabeza=(.8*go, 0, 2.2*st), respira=.6*h, fuelle=.06*h, gola=.02*h, viento=.3, cola=(2*h, 7*math.sin(a + .8), 8*math.sin(a - .4)), hombroD=(3*go, 0), hombroI=(3*go, 0), parpadoD=.6*campana(t, .52, .07), parpadoI=.6*campana(t, .52, .07)); return p, u, c, h, st
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso, con el puño a medio cerrar: k = 0 atrás, 1 adelante."""
    c = mz(V(.700 + abre, .800, -.200), V(.560, .930, .400), k); a = mz(V(-.20, .50, .82), V(-.35, .70, -.60), k); d = mz(V(-.02, -.80, .55), V(-.25, .45, .82), k); return puño('D', c, a, d, 'T', polo=(.90, -.30, -.9))
def p_caminar(t):
    """Un hacha al hombro y la otra colgando, que se mece con el paso."""
    p, u, c, h, st = camina(t); m_ = {**HI((-.720, 1.030 + .010*h, .270), HOMBRO_I['eje'], HOMBRO_I['filo'], d=HOMBRO_I['d']), **HD((.780, .790 + .012*h, .090 - .150*c), (.14, -.72, -.62 + .30*c), (.20, -.45, .85), d=(-.12, -.55, .82), polo=(1.0, -.3, -.7))}
    for a, x in m_.items(): p[a][:] = x
    return p
def p_caminar_libre(t):
    p, u, c, h, st = camina(t); p['manoD'][:] = _brazo(.5 - .40*c); p['manoI'][:] = espejo_(_brazo(.5 + .40*c)); return p
def corre(t, **k):
    """Como toro: el lomo adelante, la cabeza baja con los cuernos apuntando y las patas que golpean."""
    T = T_COR; u = t/T; a = TAU*u; c = math.cos(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(**{**dict(cadera=(0, -.095, -.010), giro=(20, 0, 0), torso=(17, 0, 0), cabeza=(17, 0, 0), furia=.35, fuelle=1.15), **{**SERIO, 'grune': (.5, .5), 'cenoD': 22, 'cenoI': 22, 'parpadoD': .38, 'parpadoI': .38, 'boca': 5}, **k}); _pasos(p, u, A_COR, .27, .34, 40, 0, .020, 8, 34)
    mas(p, cadera=(.018*st, .044*h, 0), giro=(1.6*h, -9*c, 3.4*st), torso=(-2.8*h, 13*c, -4.6*st), cabeza=(1.4*h, 0, 1.4*st), respira=.8 + .6*h, fuelle=.12*h, gola=.12 + .05*h, colaF=(0, 0, 0, .75), cola=(4*math.sin(2*a + 1.2), 6*math.sin(a + 1.0), 8*math.sin(a - .4)), viento=1.0, tela=(-.10, 0), orejaD=(-14 + 5*h, 0, 0), orejaI=(-14 + 5*h, 0, 0), nariz=-1.0*h, boca=1.5*h); return p, u, c, h, st
def p_correr(t):
    """Las dos hachas bajas, echadas atrás, y los codos abiertos: no piensa frenar."""
    p, u, c, h, st = corre(t); m_ = {**HI((-.700, .960 + .025*h, -.060 + .150*c), (-.42, -.06 + .14*c, -.92), (-.25, -.95, .0), d=(-.05, -.70, .50), polo=(1.0, .1, -.8)), **HD((.700, .960 + .025*h, -.060 - .150*c), (.42, -.06 - .14*c, -.92), (.25, -.95, .0), d=(.05, -.70, .50), polo=(1.0, .1, -.8))}
    for a, x in m_.items(): p[a][:] = x
    return p
def p_correr_libre(t): p, u, c, h, st = corre(t); p['manoD'][:] = _brazo(.5 - .62*c, .03); p['manoI'][:] = espejo_(_brazo(.5 + .62*c, .03)); return p

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .50
def AIRE(**k): return con(**{**dict(cadera=(0, .010, 0), giro=(12, 0, 0), torso=(4, 0, 0), cabeza=(2, 0, 0), pieD=pie(.060, .250, .180, 0, 14, 18, 0, 1), pieI=pie(-.060, .170, -.200, 0, -16, 56, 0, 1), cola=(10, 0, 0), colaF=(.30, 0, 0, .30), orejaD=(-10, 0, 0), orejaI=(-10, 0, 0), fuelle=1.15, furia=.25), **{**SERIO, 'parpadoD': .16, 'parpadoI': .16, 'cejaD': .03, 'cejaI': .03, 'grune': (.3, .3)}, **DOSL((-.740, 1.300, .060), (-.50, .82, -.20), (-.5, -.3, .8), d=(.05, .35, .90), polo=(1.0, .1, -.5)), **k})
AGACHA = dict(cadera=(0, -.230, -.030), giro=(20, 0, 0), torso=(18, 0, 0), cabeza=(-6, 0, 0), pieD=PZ(.090, .080, 20), pieI=PZ(-.090, -.060, -24)); ESTIRA = dict(cadera=(0, .050, .020), giro=(4, 0, 0), torso=(-8, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.050, .060, -.020, 0, 14, 48, 0, .6), pieI=pie(-.050, .030, -.120, 0, -14, 54, 0, .6))
def salta(A): return claves([(0, A(**AGACHA)), (.09, A(**ESTIRA)), (.20, A(**ESTIRA)), (T_SAL, A())])
def p_salto(): return salta(AIRE)
def flota(A, t): a = TAU*t/T_AIR; w, c = math.sin(a), math.cos(a); p = A(); mas(p, giro=(1.5*w, 0, 2*c), torso=(0, 2.5*w, 0), pieD=(0, .012*w, .024*w, *[0]*5), pieI=(0, -.012*w, -.024*w, *[0]*5), cola=(5*w, 7*c, 7*w), orejaD=(3*math.cos(2*a), 0, 0), orejaI=(3*math.cos(2*a), 0, 0)); return p
def p_aire(t): return flota(AIRE, t)
def p_aterriza():
    """Cae como un yunque: el suelo se entera, y él se queda un momento abajo, mirándote."""
    g = QI(cadera=(0, -.330, .010), giro=(22, 0, 0), torso=(24, 0, 0), cabeza=(-16, 0, 0), pieD=PZ(.170, .110, 32), pieI=PZ(-.170, -.060, -36, talon=8), fuelle=.70, furia=.25, **{**APRIETA, 'gola': .3}, **DOSL((-.690, .820, .320), (-.42, .10, .90), (0, -.9, .1), d=(.02, -.50, .85), polo=(1.0, 0, -.6))); m1 = con(AIRE(), cadera=(0, -.05, 0), giro=(14, 0, 0), pieD=PZ(.150, .100, 28), pieI=PZ(-.150, -.050, -32, talon=20))
    return claves([(0, AIRE()), (.045, m1), (.095, g), (.200, g), (.350, QI(cadera=(0, -.050, 0), torso=(4, 3, -1))), (T_ATE, P0())])
def fx_aterriza(t, W, pos): return junta(polvareda(t, .060, V(.24, .03, .16), 5, .9, .5, 0, .50), polvareda(t, .060, V(-.24, .03, -.02), 5, .9, .5, 5, .50), onda(t, .060, V(0, .04, .06), 0, 1.15, .36), piedras(t, .062, V(0, 0, .06), 6, 1.7))
T_MON = 1.2
def monta_(**k): return con(**{**dict(cadera=(0, -.500, -.050), giro=(-4, 0, 0), torso=(6, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.300, .030, .380, 0, 36, -52), pieI=pie(-.300, .030, .380, 0, -36, -52), cola=(2, 0, 0)), **k})
def MO(**k): return monta_(**{**HIL((-.690, 1.060, .260), HOMBRO_I['eje'], HOMBRO_I['filo'], d=HOMBRO_I['d'], w='T'), **HDL((.720, .960, .360), (.34, .80, .48), (.2, -.5, .8), d=(-.20, -.05, .95), w='T'), **k})
def p_monta(t): T = T_MON*2; b = aire(t, T, .45); s = S_(t, T); p = MO(); mas(p, torso=(-2*b, 0, 1.4*s), cabeza=(-1.0*b, 6*s, 1.2*s), respira=1.4*b, fuelle=.12*b, parpadoD=.6*parpadeo(t, 1.5), parpadoI=.6*parpadeo(t, 1.5), cola=(1, 6*s, 7*S_(t, T, -.15))); return p
def p_monta_corre(t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = MO(giro=(9, 0, 0), torso=(16, 0, 0), cabeza=(4, 0, 0), viento=3.0, furia=.35, **{**SERIO, 'grune': (.5, .5), 'cenoD': 22, 'cenoI': 22}); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, .016*h, 0), manoI=mm(0, .016*h, 0), gola=.10 + .05*h, colaF=(0, 0, 0, .55), cola=(8*math.sin(a + 1), 5*h, 0), orejaD=(-12 + 3*h, 0, 0), orejaI=(-12 + 3*h, 0, 0)); return p

# ------------------------------------------------------------------------------ armarlo todo
OTROS = ('rottweiler_pelea', 'rottweiler_gestos')
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, fx_idle, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, fx_idle, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in OTROS:
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    try: import rottweiler_despeja as DES
    except ModuleNotFoundError: DES = None
    def T_(n, f, T):
        def g(t):
            e.tic, e.dura = t, T; p = f(t); p['arde'][0] = t; return p if DES is None or DES.APAGADO() else DES.aplica(p, DES.en(n, t), e)
        g.sola = f; return g
    def corta(f, T, si):
        """Los efectos se apagan antes de que termine la animación: nada queda en el aire."""
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, g_, np.asarray(s, float)*k) for n, (x, g_, s) in d.items()}
        return g
    return [(n, T, T_(n, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L]
SIGUE = CL.SIGUE; REPOSO = CL.REPOSO; CL.clips = clips; posar, preparar, animar = CL.posar, CL.preparar, CL.animar
