"""Animaciones del Lobo Feroz. El esqueleto y lo que se mueve solo (tela, pelo, cola) están en lobo_feroz_huesos.py.

Con la capucha puesta es un señor de lo más educado: camina en puntas, toca la puerta antes de entrar y saluda. Con la capucha atrás, se acabó el cuento.
Lleva años guardando a Merienda para después, y siempre es después.

Los gestos salen y vuelven a Idle; los ataques, a Guardia_loop. Medidas en unidades del modelo (por ESCALA para el mundo).
"""
import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from lobo_feroz_huesos import *
import bipedo
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido, brillo

E_ = {}
BASE = dict(cadera=(0, -.040, 0), giro=(6, 0, 0), torso=(10, 0, 0), cabeza=(4, 0, 0), parpadoD=.22, parpadoI=.22, cenoD=4, cenoI=4, cejaD=0, cejaI=0, pieD=pie(.070, 0, .060, 0, 16), pieI=pie(-.070, 0, -.060, 0, -18), manoD=mano((.92, 1.12, .20), (.2, .3, .9), (.05, -.95, .30)), manoI=mano((-.95, 1.20, .25), (0, -1, 0), (-.9, 0, .3)), **PROPIO)
con, mas, claves = posturas(BASE, AT)
Z17 = [0]*17
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)                                                                      # corre una mano sin girarla

# ------------------------------------------------------------------------------ manos: el hacha se pide por donde tiene que quedar, y las manos la buscan
HOM = {'D': V(.545, 1.900, .06), 'I': V(-.545, 1.900, .06)}
def _dedos(l, Q, eje, d):
    """Hacia dónde siguen los dedos de la mano l si agarra en Q: como sigue el antebrazo, cruzado con el mango."""
    sg = 1 if l == 'D' else -1; f = np.array(d, float) if d is not None else Q - (HOM[l] + V(sg*.26, -.40, -.06)); f = f - eje*np.dot(f, eje); return uni(f) if np.linalg.norm(f) > .03 else marco(eje)[0]
def hacha(Q, eje, filo, ug=0.0, uq=0.0, u2=None, d=None, d2=None, w='R', polo=(.80, -.60, -.45), polo2=(.80, -.60, -.45), inv2=False):
    """El hacha con el punto uq del mango en Q, la cabeza hacia `eje` y el filo hacia `filo`. La mano derecha la agarra en ug y la izquierda (si u2) en u2.
    u va de -0,78 (regatón) a 1,10 (arriba). Devuelve las posturas de las manos, cuánto corre el mango en la palma y cuánto gira."""
    e = E_['e']; Q, a = np.array(Q, float), uni(np.array(eje, float)); f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); Q1 = Q + a*(ug - uq); d1 = _dedos('I', Q1, a, d); RM = M_(a, cruz(d1, a)) @ e.ma['I']['M'].T; r = dict(manoI=mano(Q1 - RM @ e.agarre['I'], a, d1, 1.0, w, polo), desliza=-ug, rueda=math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f))))
    if u2 is not None: Q2 = Q + a*(u2 - uq); a2 = -a if inv2 else a; dd = _dedos('D', Q2, a, d2); RM = M_(a2, cruz(dd, a2)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], a2, dd, 1.0, w, polo2)
    return r

def palma(l, c, d, n, cierra=.10, w='R', polo=(1.0, -.5, -.3), pulgar=.1):
    """La mano abierta con el centro de la palma en c, los dedos hacia d y la palma mirando a n."""
    e = E_['e']; d = uni(np.array(d, float)); n = np.array(n, float); n = uni(n - d*np.dot(n, d)); a = cruz(d, n) if l == 'I' else cruz(n, d); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, cierra, w, polo, pulgar)

HA_IDLE = dict(Q=(-1.020, 1.420, .300), eje=(.03, -1, .05), filo=(-.85, 0, .55), ug=.12, d=(-.10, 0, 1), polo=(1.0, -.30, -.70))
def B0(**k): return con(**{**hacha(**HA_IDLE), **k})
def GU(**k):
    """En guardia: agachado, la cabeza adelante y abajo entre los hombros, la zarpa enharinada por delante y el hacha arrastrando atrás."""
    return con(**{**dict(cadera=(-.02, -.200, -.020), giro=(14, -24, 0), torso=(20, -6, 0), cabeza=(2, 2, 0), asoma=(.10, -.06), parpadoD=.30, parpadoI=.30, cenoD=10, cenoI=10, labio=(.75, .75), boca=7, pieD=pie(.120, 0, .330, 0, 8), pieI=pie(-.140, 0, -.300, 12, -40), manoD=mano((.560, 1.330, .930), (-.80, .55, .10), (.10, .22, .97), .22, 'R', polo=(1.0, -.55, -.30), pulgar=.1), melena=.25, cola=(26, 0, -6), orejaD=(14, 6, 0), orejaI=(14, 6, 0)),
        **hacha((-.760, 1.160, -.120), (-.62, -.10, -.78), (-.55, -.80, .30), ug=.18, d=(-.35, -.75, .30), polo=(1.0, .10, -.70)), **k})

HL = (1, *HA_IDLE['Q'], *HA_IDLE['eje'], *HA_IDLE['filo'])                                                            # el hacha se queda parada sola justo donde la tenía
LI = dict(hacL=HL)
FR = lambda x=-.86, y=1.20, z=.42, d=(.10, -.70, .70), a=(.55, .55, .55), c=.35: mano((x, y, z), a, d, c, 'R', polo=(1.0, -.5, -.5))       # la mano derecha suelta

def gesto(K, T, suma=None, **k):
    """Un gesto con la mano derecha libre: suelta el hacha parada justo antes de moverse y la vuelve a tomar recién cuando la mano llegó."""
    return claves([(0, P0()), (.10, con(P0(), **LI))] + K + [(T - .30, con(P0(), **LI)), (T, P0())], suma=suma, **k)

# ------------------------------------------------------------------------------ ayudas
def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
_FI = {}
def fijo(n, t, t0, x):
    """Dónde estaba x en el segundo t0: el destello del golpe se queda ahí aunque el hacha siga."""
    if t <= t0 + .010 or n not in _FI: _FI[n] = np.asarray(x, float).copy()
    return _FI[n]
def nace(u, a=.18, b=.30): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))         # crece, se queda y se va
def en_h(W, pos, f, u, l=0.0):
    """Un punto del hacha: f hacia el filo, u a lo largo desde el centro de la cabeza."""
    e, R = E_['e'], E_['R']; return pos['Hacha'] + W['Hacha'] @ (R.EJES['HachaH'](f, u, l) - e.P['Hacha'])
def boca_(W, pos, z=.80, y=-.16): e, R = E_['e'], E_['R']; return pos['Cabeza'] + W['Cabeza'] @ (R.hk(0, y, z) - e.P['Cabeza'])
def en_cab(W, pos, x, y, z): e, R = E_['e'], E_['R']; return pos['Cabeza'] + W['Cabeza'] @ (R.hk(x, y, z) - e.P['Cabeza'])
def chimenea(W, pos): e, R = E_['e'], E_['R']; return pos['CasaI'] + W['CasaI'] @ (R.trofeos.CASA['boca'] - e.P['CasaI'])
def palma_c(W, pos, l='I'): e = E_['e']; return pos['Mano' + l] + W['Mano' + l] @ e.agarre[l], W['Mano' + l] @ e.ma[l]['n'], W['Mano' + l] @ e.ma[l]['d']
def palma_p(p, l='I'):
    """El centro de la palma según la postura (solo si la mano va en medidas del suelo)."""
    e = E_['e']; q = p['mano' + l]; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return q[:3] + RM @ e.agarre[l], RM @ e.ma[l]['n']
def aro_(t, t0, c, r1, dura=.5, r0=.15, nom='Onda', alto=1.0): u = (t - t0)/dura; r = mz(r0, r1, 1 - (1 - u)**2.2) if 0 < u < 1 else 0; return {nom: (np.asarray(c, float), I3, V(r, max(.03, alto*(1 - u)**1.2), r))} if 0 < u < 1 else {}
def grieta(t, t0, c, e=1.0, dura=1.1, gi=0.0): u = (t - t0)/dura; return {'Grieta': (np.asarray(c, float), ry(gi), V(1, 1 - .7*u, 1)*e*min(1, u*14)*(1 if u < .7 else suave((1 - u)/.3)))} if 0 < u < 1 else {}
def esquirlas(t, t0, c, v=(0, 1, 1), n=10, base=0, dura=.42, abre=2.4, fuerza=1.0, sem=3, e=1.0, nom='Esquirla'):
    """Astillas de hielo (o chispas) que saltan del golpe y caen."""
    az = random.Random(sem); d = {}; u = t - t0
    if 0 < u < dura:
        for i in range(n):
            w = np.asarray(v, float)*fuerza + V(az.uniform(-1, 1), az.uniform(-.5, 1), az.uniform(-1, 1))*abre; x = np.asarray(c, float) + w*u - V(0, bipedo.G_*.5*u*u, 0); vv = w - V(0, bipedo.G_*u, 0)
            if x[1] > .02: d[f'{nom}{base + i}'] = (x, lleva(Z_, uni(vv)), e*nace(u/dura, .06, .45)*az.uniform(.6, 1.25))
    return d
def copos(t, t0, c, n=8, dura=1.4, sem=4, v=1.0, base=0, sube=.45, e=1.0):
    """Copos que se sueltan y bajan meciéndose."""
    az = random.Random(sem); d = {}
    for i in range(n):
        a, r, dl, su = az.uniform(0, TAU), az.uniform(.4, 1.0)*v, az.uniform(0, .10), az.uniform(-.25, .35)*v; u = (t - t0 - dl)/dura
        if 0 < u < 1: q = 1 - (1 - min(1, u*3))**2; d[f'Copo{(base + i) % 14}'] = (np.asarray(c, float) + V(math.cos(a)*r*q + .08*math.sin(7*u + a), (sube + su)*q - .8*u*u, math.sin(a)*r*q), ry(a + 2*u) @ rx(1.6*u + a) @ rz(3*u), e*nace(u, .06, .25)*az.uniform(.8, 1.3))
    return d
def admira(t, t0, W, pos, dura=.75): u = (t - t0)/dura; return {'Admira': (en_cab(W, pos, 0, .92 + .06*math.sin(math.pi*min(1, u*3)), .10), rz(-.12), nace(u, .12, .2)*(1.45 + .5*campana(u, .12, .12)))} if 0 < u < 1 else {}
def corazones(t, t0, c, n=3, dura=.9): return {f'Corazon{i}': (np.asarray(c, float) + V(.10*(i - 1) + .05*math.sin(6*u + i), .10 + .42*u, .06*i), ry(.6*math.sin(4*u + i)), nace(u, .15, .3)*(1.0 - .2*i)) for i in range(n) for u in ((t - t0 - .13*i)/dura,) if 0 < u < 1}
def zetas(t, t0, t1, W, pos, T=1.5):
    d = {}
    for i in range(3):
        for k in range(int((t1 - t0)/T) + 1):
            s0 = t0 + .45*i + T*k; u = (t - s0)/1.35
            if 0 < u < 1 and s0 < t1 - .2: d[f'Zeta{i}'] = (en_cab(W, pos, .30, .45, .30) + V(.25*u + .06*math.sin(6*u), .80*u, .10), rz(-.35*math.sin(5*u)), nace(u, .2, .4)*(1.1 + 1.2*u))
    return d
def tocs(t, L, c, n):
    """Rayitas de «toc» donde golpean los nudillos."""
    d = {}
    for k, t0 in enumerate(L):
        u = (t - t0)/.26
        if 0 < u < 1: d.update({f'Toc{i}': (np.asarray(c, float) + uni(np.array(n, float))*(.08 + .16*u), lleva(Z_, uni(np.array(n, float))) @ rz(TAU*i/3 + k), nace(.1 + .9*u, .12, .5)*(1.0 + .8*u)) for i in range(3)})
    return d
def soplo(t, t0, t1, W, pos, largo, ancho=1.0, base=0, dire=None, e0=.12):
    """El chorro de viento que sale de la boca entre t0 y t1. largo y ancho en medidas del modelo."""
    if not t0 < t < t1 + .22: return {}
    f = uni(W['Cabeza'] @ V(0, -.10, 1)) if dire is None else uni(np.array(dire, float)); c = boca_(W, pos, .84, -.14); k = suave((t - t0)/e0)*(1 - suave((t - t1)/.22)); d = {}; R0 = lleva(Z_, f)
    for i in range(3): L = largo*(1 - .12*i)*(.35 + .65*suave((t - t0)/(e0*2.2))); d[f'Soplo{i}'] = (c - f*.05, R0 @ rz((14 + 4*i)*(t - t0)*(1 if i != 1 else -1) + i), V(ancho*(1 + .05*math.sin(31*t + i)), ancho*(1 + .05*math.cos(27*t + i)), L)*max(.002, k))
    for i in range(5): u = ((t - t0)*1.9 + i/5) % 1.0; d[f'Aro{i}'] = (c + f*largo*u, R0 @ rz(12*t + i*1.3), V(1, 1, 1)*(.10 + .86*u**.85)*ancho*k*(1 if u < .75 else suave((1 - u)/.25)))
    return d
def humito(T, k=None):
    """El humo de la chimenea: sigue saliendo en todas las animaciones y calza con el bucle. k(t): cuánto humo sale."""
    v = max(1, int(round(T/2.1)))
    def f(t, W, pos):
        c = chimenea(W, pos); d = {}; q = 1.0 if k is None else k(t)
        for i in range(5): u = (v*t/T + i/5) % 1.0; a = i*2.1 + 3*u; d[f'HumoC{i}'] = (c + V(.05*math.sin(a) - .05*u, .03 + .62*u, .05*math.cos(a) - .16*u*u), ry(a) @ rx(u*2), max(.002, q*(.45 + 1.25*u)*nace(u, .16, .55)))
        return d
    return f
def merienda(p, t, T, mira=0.0, sube=0.0, contenta=0.0):
    """Lo que hace Merienda mientras tanto: mira para todos lados, mueve las orejas y pestañea."""
    v = max(1, int(round(T/3.5))); a = TAU*v*t/T; mas(p, ovC=(-4 + 3*math.sin(a + 1) - 6*sube, 14*math.sin(a)*(1 - mira) + 58*mira, 4*math.sin(a + .6)), ovT=(0, .004*math.sin(2*a), .018 + .006*math.sin(a + 2)), ovO=(6 + 8*max(0, math.sin(2*a + 1))**4, 6 + 8*max(0, math.sin(2*a + 2.4))**4)); p['ovG'][0] = max(p['ovG'][0], contenta)
def gira(t, T, v=1, a=16, b=9): return a*math.sin(TAU*v*t/T) + b*math.sin(TAU*2*v*t/T + 1.1)

# ------------------------------------------------------------------------------ quieto
T_IDLE = 7.0
def p_idle(t):
    """Apoyado en el hacha, tranquilo, de lo más educado. Mira de reojo la ventana del hombro, se relame… y se hace el que no."""
    T = T_IDLE; b = aire(t, T/2); s = seno(t, T); p = B0(); par = max(campana(t, c, .11) for c in (.70, 1.98, 3.52, 5.30, 5.52)); mi = tramo(t, 2.30, 3.42, .34, .18); re = tramo(t, 2.70, 3.38, .20, .14); of = tramo(t, 4.20, 5.00, .2, .2)
    cab = curva([(0, 2), (.45, 1), (.90, 27), (1.80, 28), (2.45, -36), (3.30, -38), (3.62, 8), (4.40, 10), (5.10, -8), (6.10, -4), (7, 2)], t)
    mas(p, cadera=(-.012 + .014*s, .012*b - .006, 0), giro=(0, 1.2*s, -1.0 - 1.2*s), torso=(-2.6*b + .9, cab*.12, 1.6*s), cabeza=(-1.0*b + 4*mi - 5*of, cab, 2.0*s - 7*mi), respira=1.4*b - .25, mirada=(4*math.sin(TAU*t/T*2 + 1)*(1 - mi) - 3*mi, -2 + 2*mi), parpadoD=.78*par - .10*mi, parpadoI=.78*par - .10*mi, cenoD=-7*mi, cenoI=-9*mi, cejaD=.10*mi, cejaI=.16*mi, manoD=mm(.006*s, .012*b, .010*s), boca=5*re, lengua=(.62*re, .20*re), nariz=-5*of*math.sin(TAU*t*4.5),
        orejaD=(0, 0, 26*campana(t, 1.35, .16) + 20*campana(t, 4.55, .15)), orejaI=(0, 0, 24*campana(t, 4.40, .15)), cola=(3 + 2*b, 9*s, 4*math.sin(TAU*t/T*2)), melena=.04*b, veleta=gira(t, T))
    merienda(p, t, T, mira=mi, contenta=float(2.62 < t < 3.50)); return p
T_GUA = 2.2
def p_guardia(t):
    """En combate: gruñe agachado, la zarpa enharinada abre y cierra las uñas y la cola va de lado a lado."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.018*w, -.026*b, .010*w), giro=(0, 2.0*w, 0), torso=(2.0*b, 0, 1.2*w), cabeza=(-2.0*b, -2.2*w, 1.8*w), respira=1.1*b, manoD=(.014*w, .020*b, .016*b, .02*w, 0, .03*w, 0, .04*b, 0, .22*b, *[0]*7), melena=.10*b, cola=(3*b, 13*w, 5*w), boca=2.5*b, labio=(.15*b, .10*b), veleta=gira(t, T, 1, 24, 10), parpadoD=.6*campana(t, 1.50, .09), parpadoI=.6*campana(t, 1.50, .09))
    merienda(p, t, T); return p
def _sola(p):
    """La postura sin lo de Merienda: cada animación se lo vuelve a sumar (si no, quedaría dos veces y pega un saltito al empezar)."""
    for k in ('ovT', 'ovC', 'ovO', 'ovG'): p[k][:] = 0
    return p
def P0(): return _sola(p_idle(0.0))
def G0(): return _sola(p_guardia(0.0))

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = 1.36, .30
def baston(y, z, inc=0.0): return hacha((-1.080, .30 + y, z), (-.03, 1, .10 + inc), (-.12, 0, 1), ug=.36, uq=-.78, d=(.25, -.15, 1), polo=(1.0, -.35, -.75))          # el hacha de bastón: apoya el regatón
def p_caminar(t):
    """Paseo de caballero: la espalda derecha, el hacha de bastón, y una cola que lo delata."""
    T = T_CAM; u = t/T; a = TAU*u; s, c = math.sin(a), math.cos(a); h = .5 - .5*math.cos(2*a); v = (u + .06) % 1.0; k = v/.60 if v < .60 else 1 - (v - .60)/.40; y = -.30 if v < .60 else -.30 + .17*math.sin(math.pi*(v - .60)/.40); z = .52 - .60*k; p = B0(giro=(4, 0, 0), torso=(5, 0, 0), cabeza=(0, 0, 0), parpadoD=.36, parpadoI=.36, cenoD=-2, cenoI=-2, **baston(y, z, -.20*(k - .5)))
    p['pieD'][:] = pie_ciclo(u, A_CAM, .24, .60, 26, 0, .015, 9, 14); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .24, .60, 26, 0, -.015, -9, 14)
    mas(p, cadera=(.030*math.cos(a + .5), .020*h - .030, 0), giro=(0, 6*c, 3.4*math.sin(a + .5)), torso=(1.5*h, -9*c, -2.8*math.sin(a + .5)), cabeza=(-1.5*h, 2*c, -1.8*s), respira=.4*h, manoD=mm(-.02, .03*h, -.13*c), cola=(16 + 4*h, 20*math.sin(a + .8), 12*math.sin(a + 1.4)), viento=1.1, orejaD=(3*h, 0, 0), orejaI=(3*h, 0, 0), parpadoD=.5*campana(t, .70, .08), parpadoI=.5*campana(t, .70, .08), veleta=gira(t, T, 1, 20, 8))
    merienda(p, t, T); mas(p, ovT=(0, .008*math.sin(2*a), 0)); return p
T_COR, A_COR = .62, .44
def zanco(u, x, z0, z1, apoyo, alto, sg):
    """La mano que corre: apoya adelante, empuja hacia atrás y vuelve por el aire."""
    u %= 1.0
    if u < apoyo: k = u/apoyo; return mano((x, .115, mz(z0, z1, k)), (-sg, .05, .10), (0, -.10 - .30*k, 1), .10, 'R', polo=(.55, .45, -.90), pulgar=.1)
    k = (u - apoyo)/(1 - apoyo); q = k - .10*math.sin(TAU*k); y = .115 + alto*math.sin(math.pi*k**.9); return mano((x, y, mz(z1, z0, q)), (-sg, .05, .10), (0, -.95 + 1.35*k, .75), .30 + .30*math.sin(math.pi*k), 'R', polo=(.55, .45, -.90), pulgar=.3)
def galope(t, T, A, z0, z1, k=1.0):
    """En cuatro patas, con el hacha cruzada en los dientes y la capa volando. A y z0-z1: cuánto alcanzan los pies y las manos; k: con cuánto brío."""
    u = t/T; a = TAU*u; e = math.sin(a + .4); p = GU(cadera=(0, -.345 + .085*k*math.sin(a + 1.9), -.18), giro=(47 + 9*k*e, 0, 0), torso=(27 - 17*k*e, 0, 0), cabeza=(-4 + 4*math.sin(a + 1.2), 0, 0), asoma=(.05, .06), hacB=1.0, boca=9, labio=(.8, .8), melena=.55, orejaD=(-34, 4, 0), orejaI=(-34, 4, 0), cola=(8 + 14*math.sin(a + 2.2), 5*math.sin(a), 12*math.sin(a + 3.0)), viento=7.5*k, tela=(.30, 70), parpadoD=.22, parpadoI=.22, veleta=20*math.sin(2*a), respira=.8*max(0, e))
    p['pieD'][:] = pie_ciclo(u + .02, A, .30*k, .36, 40, 10, .030, 6, 34); p['pieI'][:] = pie_ciclo(u + .13, A, .30*k, .36, 40, 10, -.030, -6, 34)
    p['pieD'][2] += .10; p['pieI'][2] += .10; p['manoD'][:] = zanco(u + .52, .330, z0, z1, .36, .34*k, 1); p['manoI'][:] = zanco(u + .64, -.330, z0, z1, .36, .34*k, -1)
    mas(p, ovC=(-14 + 8*math.sin(a), 0, 0), ovT=(0, .018*math.sin(a + 2.4), .030), ovO=(52 + 16*math.sin(2*a), 52 + 16*math.sin(2*a + .8)), ovG=1.0); return p
def p_correr(t):
    """Se acabó el caballero: a todo galope. Merienda va feliz, con las orejas al viento."""
    return galope(t, T_COR, A_COR, 1.42, .56)
T_TRO = .66
def p_trotar(t):
    """El mismo galope, más corto: es el paso con que persigue en el juego (allá va a 3 bloques por segundo; el de la película, a 5,5)."""
    return galope(t, T_TRO, .272, 1.257, .727, .68)
T_AVA, A_AVA = 1.16, .21
def p_avanzar(t):
    """Acecha: los pies van de a uno, la cabeza no se mueve y el hacha arrastra atrás."""
    T = T_AVA; u = t/T; a = TAU*u; c = math.cos(a); h = .5 - .5*math.cos(2*a); p = GU(); p['pieD'][:] = pie_ciclo(u, A_AVA, .15, .62, 18, 0, .060, 6, 8); p['pieI'][:] = pie_ciclo(u + .5, A_AVA, .15, .62, 18, 0, -.090, -22, 8); mas(p, cadera=(.022*c, -.022*h, 0), giro=(0, 4*c, 2.0*math.sin(a)), torso=(2*h, -4*c, 0), cabeza=(-2*h, 0, 0), respira=.7*h, manoD=mm(.02*c, .02*h, .05*c), manoI=mm(0, .01*h, .02*c), viento=.8, melena=.10*h, cola=(2*h, 12*math.sin(a), 0), veleta=gira(t, T)); merienda(p, t, T); return p

# ------------------------------------------------------------------------------ gracias
T_TOC = 5.8; G_TOC = (1.10, 1.34, 1.58)
def _toc():
    """Toca la puerta que lleva en el brazo, pone la oreja y asoma la patita blanca por debajo, como en el cuento. Nadie abre: le da un soplidito y la puerta da la vuelta entera."""
    PD = lambda y=0, z=0, x=0, d=(-.05, -1, .22), a=(-1, 0, .1), c=.10: dict(manoD=mano((.260 + x, 1.130 + y, .800 + z), a, d, c, 'R', polo=(.75, .90, -.10), pulgar=.1), puerta=(.10, .10, 1, 1)); a = con(P0(), **LI, **PD(), torso=(17, 13, 0), giro=(6, 4, 0), cadera=(0, -.07, -.03), cabeza=(22, 16, 0), manoI=FR(-.14, 1.36, 1.04, (.70, .05, -.50), (.15, .95, .20), .95), cejaD=.06, cejaI=.06, parpadoD=.34, parpadoI=.34, cenoD=-4, cenoI=-4, mirada=(2, -5)); k0 = con(a, manoI=FR(.000, 1.390, 1.070, (.72, .10, -.55), (.15, .95, .20), .95), torso=(17, 16, 0)); k1 = con(a, manoI=FR(.105, 1.390, .990, (.72, .10, -.55), (.15, .95, .20), .95), torso=(18, 18, 0))
    o = con(a, manoI=FR(-.62, 1.30, .60, (.35, -.30, .85), (.2, .8, -.3), .4), cadera=(.03, -.17, -.05), giro=(9, 4, 0), torso=(24, 10, 10), cabeza=(26, -14, 26), orejaD=(16, -10, 30), parpadoD=.62, parpadoI=.42, mirada=(5, -3), **PD(.13, .03, .12)); pw = lambda s: con(o, cadera=(0, -.12, -.04), torso=(20, 8, 0), giro=(7, 4, 0), cabeza=(6, 6, 6*s), **PD(-.02, .03, .03 + .03*s, (.42*s, -.80, .55), (-1, -.30*s, .5), .02), boca=5, parpadoD=.18, parpadoI=.18, cejaD=.18, cejaI=.18, cenoD=-12, cenoI=-12, mirada=(0, 2), orejaD=(-4, 0, 0))
    so = con(a, cabeza=(34, 12, 0), torso=(23, 13, 0), asoma=(.05, 0), boca=9, labio=(0, 0), panza=-.15, manoI=FR(-.62, 1.30, .60, (.35, -.30, .85), (.2, .8, -.3), .4), cenoD=6, cenoI=6); ai = con(so, panza=.55, boca=3, cabeza=(8, 14, 0), torso=(8, 13, 0), asoma=(0, .02), respira=2.0); mi = con(so, boca=2, asoma=(.02, 0), cabeza=(28, 14, 6), parpadoD=.05, parpadoI=.05, cejaD=.2, cejaI=.2); sh = B0(**LI, manoI=mano((-.930, 1.520, .560), (-.60, .35, .70), (-.55, .55, .60), .10, 'R', polo=(1.0, -.7, -.3), pulgar=.05), manoD=mano((.930, 1.520, .560), (.60, .35, .70), (.55, .55, .60), .10, 'R', polo=(1.0, -.7, -.3), pulgar=.05), hombroD=(12, 0), hombroI=(12, 0), cabeza=(2, 0, 9), cejaD=.16, cejaI=.16, cenoD=-8, cenoI=-8, parpadoD=.40, parpadoI=.40)
    def suma(p, t):
        merienda(p, t, T_TOC, mira=.8*tramo(t, .9, 3.2, .2, .3)); p['post'][:] = 1 - ps(t, 1.10, 1.22)*(1 - ps(t, 2.55, 2.95)); p['ov'][0] = 1 - ps(t, 1.06, 1.18)*(1 - ps(t, 2.65, 3.05)); p['veleta'][0] = gira(t, T_TOC) + 720*ps(t, 4.10, 5.70); q = 1 - (1 - min(1, max(0, (t - 4.08)/.78)))**2.4
        if 0 < q < 1: a_ = math.atan2(.10, 1) + TAU*2*q; p['puerta'][:3] = (math.sin(a_), .10, math.cos(a_))
    return gesto([(.62, a), (1.00, k0), (1.10, k1), (1.22, k0), (1.34, k1), (1.46, k0), (1.58, k1), (1.78, a), (2.10, o), (2.52, con(o, cabeza=(27, -12, 30))), (2.80, pw(1)), (2.98, pw(-1)), (3.16, pw(1)), (3.34, pw(-1)), (3.66, ai), (3.90, ai), (4.06, so), (4.36, so), (4.52, mi), (4.80, mi), (5.06, sh), (5.26, sh)], T_TOC, suma=suma)
def fx_toc(t, W, pos): e, R = E_['e'], E_['R']; c = pos['Puerta'] + W['Puerta'] @ (-R.trofeos.PUERTA['up']*.02 + R.trofeos.PUERTA['n']*.04); n = W['Puerta'] @ R.trofeos.PUERTA['n']; return junta(tocs(t, G_TOC, c, n), soplo(t, 4.04, 4.34, W, pos, .55, .32), copos(t, 4.10, c, 4, 1.0, 5, .4, 0, .2, .7))

T_DES = 8.6
def _despues():
    """Todos los días le toca a Merienda. La baja de su casa, la mira, abre la boca… ella le da un beso en la nariz. Mira si alguien vio, y la devuelve."""
    e = E_['e']; look = B0(cabeza=(6, -44, -4), torso=(6, -10, 0), mirada=(-2, 0), lengua=(.5, .2), boca=6, parpadoD=.14, parpadoI=.14, cenoD=-6, cenoI=-6); PM = lambda c, d=(-.30, .06, 1), n=(0, 1, .05): palma('I', c, d, n, .08, polo=(1.0, -.6, -.35)); wi = con(look, **LI, lengua=(0, 0), boca=0, manoI=PM((-.830, 1.995, .520), (-.10, .10, 1)), cabeza=(6, -48, 0)); fr = con(wi, manoI=PM((-1.120, 1.560, .985)), cabeza=(9, -50, 0), torso=(12, -16, 0), giro=(4, -8, 0), boca=12, lengua=(.8, .45), parpadoD=.06, parpadoI=.06, cejaD=.14, cejaI=.14, mirada=(-2, -7), labio=(.3, .3))
    up = con(fr, manoI=PM((-1.020, 1.830, 1.080)), cabeza=(-3, -48, 0), boca=33, lengua=(.95, .30), labio=(.8, .8), orejaD=(-10, 0, 0), orejaI=(-10, 0, 0), cenoD=4, cenoI=4); be = con(up, manoI=PM((-.985, 1.905, 1.130)), boca=30); fz = con(up, manoI=PM((-1.020, 1.840, 1.080)), boca=9, lengua=(.2, .1), labio=(0, 0), parpadoD=-.10, parpadoI=-.10, ojo=1.05, cejaD=.26, cejaI=.26, cenoD=-10, cenoI=-10, cabeza=(-6, -46, 0), orejaD=(-26, 16, 0), orejaI=(-26, 16, 0), mirada=(-3, -4)); l1 = con(fz, manoI=PM((-1.060, 1.700, 1.030)), boca=0, cabeza=(0, 40, 0), torso=(8, 6, 0), mirada=(7, 0), parpadoD=.05, parpadoI=.05); l2 = con(l1, cabeza=(0, -70, 0), torso=(8, -14, 0), mirada=(-7, 0)); sg = con(fr, boca=2, lengua=(0, 0), labio=(0, 0), parpadoD=.62, parpadoI=.62, cenoD=-12, cenoI=-12, cejaD=.12, cejaI=.12, cabeza=(14, -50, -6), torso=(15, -14, 0), respira=-.6, manoI=PM((-1.060, 1.640, 1.020)))
    bk = con(wi, parpadoD=.40, parpadoI=.40, cenoD=-8, cenoI=-8, cabeza=(4, -50, -6)); pa = con(bk, manoI=mano((-.800, 2.520, .330), (.55, .30, .60), (.35, -.75, -.30), .30, 'R', polo=(1.0, .2, -.2), pulgar=.3), feliz=0, parpadoD=.50, parpadoI=.50); pb = con(pa, manoI=mano((-.795, 2.455, .320), (.55, .30, .60), (.35, -.75, -.30), .30, 'R', polo=(1.0, .2, -.2), pulgar=.3))
    def suma(p, t):
        c, n = palma_p(p); L_ = E_['R'].trofeos.CASA; k = suave((t - 1.60)/.30)*(1 - suave((t - 6.62)/.34)); s1, s2 = (t - 1.60)/.34, (t - 6.62)/.36; ho = .10*math.sin(math.pi*min(1, max(0, s1))) + .12*math.sin(math.pi*min(1, max(0, s2)))
        w = ps(t, 3.55, 3.75)*(1 - ps(t, 4.05, 4.25)); p['ovL'][:] = (k, c[0] + .02, c[1] + .005 + ho, c[2] + .02, mz(20, 118, ps(t, 1.85, 2.3)*(1 - ps(t, 6.3, 6.6))), -10*w, 0); feliz_ = 2.5 < t < 3.45 or 3.72 < t < 6.4
        merienda(p, t, T_DES, mira=.8*tramo(t, .5, 1.5, .2, .1)); p['ovC'][:] = p['ovC']*(1 - k) + k*np.array([-24 - 8*w, 0, 8*math.sin(t*3)*(1 - w)]); p['ovT'][:] = p['ovT']*(1 - k) + k*np.array([0, .035*w, .075*w]); p['ovG'][0] = float(feliz_); p['ovO'][:] = 14 + 6*math.sin(t*5); p['ovW'][0] = math.sin(t*13)*k*float(feliz_); p['veleta'][0] = gira(t, T_DES)
    return gesto([(.60, con(look, **LI)), (1.20, con(wi, manoI=PM((-.900, 1.900, .600)))), (1.55, wi), (1.92, con(wi, manoI=PM((-.860, 1.970, .560)))), (2.45, fr), (3.00, con(fr, cabeza=(10, -51, 4))), (3.40, up), (3.62, up), (3.80, be), (4.00, be), (4.12, fz), (4.62, fz), (4.92, l1), (5.15, l1), (5.42, l2), (5.66, l2), (5.98, sg), (6.18, sg), (6.55, bk), (6.98, con(bk, manoI=PM((-.950, 1.900, .560)))), (7.25, pa), (7.36, pb), (7.48, pa), (7.60, pb), (7.72, pa)], T_DES, suma=suma)
def fx_despues(t, W, pos):
    d = {}; u = (t - 2.62)/.85
    if 0 < u < 1: d['Gota'] = (boca_(W, pos, .70, -.24) + V(0, -.05 - .95*max(0, u - .35)**2*2.2, 0), I3, 1.15*nace(u, .3, .12))
    return junta(d, corazones(t, 3.84, en_cab(W, pos, 0, .10, .86)), polvo(t, 7.38, chimenea(W, pos) + V(.12, -.18, .10), 3, .5, .4, abre=.3), brillo(t, 5.98, boca_(W, pos, .8, -.3), 0, 0.01, .1))

T_CUE = 8.0; E_CUE = .270
def _cuento():
    """Se pone los lentes y lee su cuento. Va todo bien hasta que llega al final. Esa página se la come."""
    BK = lambda x=.400, y=1.350, z=.880, n=(-.15, .60, -.78): palma('D', (x, y, z), (.05, .80, .60), n, .22, polo=(1.0, -.8, -.1)); FI = lambda x, y, z, c=.45: FR(x, y, z, (.62, .05, .60), (-.30, .90, .30), c); rd = B0(**LI, lentesK=1, giro=(4, 5, 0), cabeza=(13, 21, 0), torso=(8, 15, 0), manoD=BK(), manoI=FI(.080, 1.430, .690), parpadoD=.42, parpadoI=.42, cenoD=-4, cenoI=-4, mirada=(1, -12)); f = lambda x, m_: con(rd, manoI=FI(.060 + .14*x, 1.440 - .02*x, .675 + .06*x), mirada=(-1 + 6*x, -12), cabeza=(13, 18 + 6*x, m_)); gl = B0(**LI, cabeza=(14, 0, 0), manoI=mano((-.330, 1.620, .640), (.60, .70, .10), (.55, .30, .50), .55, 'R', polo=(1.0, -.6, -.3)), manoD=BK(.48, 1.16, .80)); g2 = con(gl, lentesK=1, cabeza=(10, -4, 0), manoI=mano((-.300, 2.120, 1.000), (.55, .75, -.10), (.60, .20, -.30), .55, 'R', polo=(1.0, -.6, -.1)))
    ha = con(f(.4, 6), boca=9, cejaD=.10, cejaI=.10, cenoD=-10, cenoI=-10, parpadoD=.50, parpadoI=.50); tu = con(rd, manoI=FI(.260, 1.450, .770, .6)); tv = con(rd, manoI=FI(-.040, 1.450, .670, .6)); qu = con(rd, cabeza=(3, 20, -6), torso=(1, 13, 0), parpadoD=-.05, parpadoI=.02, ojo=1.03, cejaD=.24, cejaI=.12, cenoD=4, cenoI=10, boca=7, orejaD=(-14, 8, 0), orejaI=(-14, 8, 0), manoD=BK(.400, 1.420, .880)); en = con(qu, cabeza=(15, 22, 0), torso=(10, 15, 0), cenoD=20, cenoI=20, parpadoD=.36, parpadoI=.36, labio=(.9, .9), cejaD=0, cejaI=0, melena=.30, manoI=FI(.160, 1.430, .770, .9)); rp = con(en, manoI=FR(-.460, 2.000, .760, (-.20, .30, .75), (.2, .75, -.40), .95), cabeza=(8, -10, 0), torso=(4, -8, 0), giro=(5, 0, 0), boca=12); ar = con(rp, manoI=FR(-.400, 1.760, .740, (.35, .10, .75), (.2, .85, -.30), 1.0), manoD=BK(.52, 1.200, .800)); co = con(ar, manoI=FR(-.260, 1.830, 1.050, (.35, .30, .40), (.2, .85, -.30), 1.0), boca=28, cabeza=(-4, -8, 0), labio=(.3, .3))
    m1 = con(ar, manoI=FR(-.560, 1.480, .640, (.20, -.30, .80), (.3, .8, .1), .5), boca=0, cabeza=(2, 6, 6), labio=(0, 0), cenoD=2, cenoI=2, parpadoD=.55, parpadoI=.55); m2 = con(m1, boca=11, cabeza=(-2, 6, 6)); gu = con(m1, cabeza=(-14, 4, 0), panza=.35, parpadoD=.9, parpadoI=.9); ok = con(m1, cabeza=(0, 14, -4), labio=(.5, .5), cenoD=-4, cenoI=-4, cejaD=.12, cejaI=.12, parpadoD=.34, parpadoI=.34); so = con(ok, lentesK=1, cabeza=(4, 0, 0), manoI=mano((-.300, 2.100, 1.000), (.55, .75, -.10), (.60, .20, -.30), .55, 'R', polo=(1.0, -.6, -.1)))
    def suma(p, t): p['lentesK'][0] = ps(t, .82, .90)*(1 - ps(t, 7.20, 7.28)); merienda(p, t, T_CUE, mira=.7*tramo(t, 1.2, 6.8, .4, .4), contenta=float(1.8 < t < 3.6)); p['veleta'][0] = gira(t, T_CUE); p['cola'][1] += 16*math.sin(TAU*t*1.4)*tramo(t, 1.4, 3.6, .3, .3)
    return gesto([(.55, gl), (.86, g2), (1.30, f(0, 0)), (1.70, f(1, 0)), (1.90, f(0, 2)), (2.30, f(1, 2)), (2.55, ha), (2.68, con(ha, boca=3)), (2.81, ha), (2.94, con(ha, boca=3)), (3.15, tu), (3.45, tv), (3.70, f(0, 0)), (4.00, f(.8, 0)), (4.18, qu), (4.62, qu), (4.85, en), (5.02, en), (5.16, rp), (5.40, ar), (5.62, con(ar, manoI=FR(-.380, 1.720, .760, (.35, .10, .75), (.2, .85, -.30), 1.0))), (5.82, co), (5.92, con(co, boca=2)), (6.05, m2), (6.17, m1), (6.29, m2), (6.41, m1), (6.53, m2), (6.62, m1), (6.78, gu), (7.00, ok), (7.24, so), (7.46, con(ok, lentesK=0, cabeza=(6, 0, 0)))], T_CUE, suma=suma)
def libro_mano(W, pos, k, abre=1.0, e_=E_CUE):
    """El cuento, abierto sobre la palma izquierda. abre: 0 = cerrado."""
    if k < .004: return {}
    c, n, d = palma_c(W, pos, 'D'); s = cruz(d, n); R = np.array([s, n, -d]).T; c = c + n*.03 + d*.05; ce = 1 - abre; return {'LibroA': (c, R @ rz(math.radians(9*abre)), e_*k), 'LibroB': (c + R @ V(0, .20*e_*k*ce, 0), R @ rz(math.radians(-178*ce - 9*abre)), e_*k)}
def fx_cuento(t, W, pos):
    d = libro_mano(W, pos, suave((t - 1.02)/.16)*(1 - suave((t - 7.28)/.14)), suave((t - 1.10)/.22)*(1 - suave((t - 6.95)/.22))); u = (t - 3.18)/.32
    if d and 0 < u < 1: c, R, s = d['LibroA']; d['Pagina0'] = (c + R @ V(0, .004, 0), R @ rz(math.radians(170*suave(u))), E_CUE)
    h, n, _ = palma_c(W, pos, 'I'); k = ps(t, 5.06, 5.12)*(1 - ps(t, 5.36, 5.42))
    if k > 0: d['Hoja'] = (h + V(.05, -.10, .10), ry(.5) @ rx(1.2 + .4*math.sin(20*t)), .50*k)
    k = ps(t, 5.36, 5.44)
    if k > 0 and t < 5.96: x = h + n*.04 if t < 5.82 else mz(h, boca_(W, pos, .60, -.18), (t - 5.82)/.12); d['HojaB'] = (x, ry(9*t), .34*k*(1 if t < 5.90 else max(.01, 1 - (t - 5.90)/.06)))
    return junta(d, brillo(t, .90, en_cab(W, pos, -.16, .10, .52), 0, .8, .3), brillo(t, 7.02, boca_(W, pos, .72, -.18), 1, .7, .35), admira(t, 4.12, W, pos, .6))

T_SIE = 8.2
def _siesta():
    """Se pone el gorro de la abuela y se duerme apoyado en el hacha. Ronca tan fuerte que da vuelta la veleta y Merienda cierra los postigos. Hasta que se le resbala el mango."""
    cp = B0(**LI, capucha=0, manoI=mano((-.420, 2.560, .160), (.60, .60, .20), (.40, -.40, .60), .5, 'R', polo=(1.0, .1, -.5)), cabeza=(6, -6, 0), parpadoD=.50, parpadoI=.50, cenoD=-6, cenoI=-6); ap = hacha((-.300, 1.835, .620), (-.03, -1, .03), (-.85, 0, .55), ug=-.60, uq=-.60, u2=-.72, d=(.55, -.15, .80), d2=(-.70, -.10, .70), polo=(.45, -1.0, -.2), polo2=(.45, -1.0, -.2)); s = B0(capucha=0, gorroK=1, **ap, cadera=(-.05, -.09, .10), giro=(10, -4, 0), torso=(17, -4, 0), cabeza=(24, -6, 12), parpadoD=1, parpadoI=1, cenoD=-6, cenoI=-6, orejaD=(20, 26, 0), orejaI=(16, 22, 0), pieD=pie(.120, 0, .02, 0, 22), pieI=pie(-.060, 0, -.12, 12, -12), cola=(-6, 0, 0))
    y1 = con(cp, capucha=0, gorroK=1, manoI=FR(), boca=34, lengua=(.3, 0), cabeza=(-16, 0, 6), torso=(2, 0, 0), parpadoD=1, parpadoI=1, respira=2.4, orejaD=(-20, 10, 0), orejaI=(-20, 10, 0)); ax2 = hacha((-.700, 1.600, .760), (.40, -.90, .10), (-.80, -.3, .55), ug=-.60, uq=-.60, d=(.55, -.15, .80), polo=(1.0, -.5, -.3)); r = con(s, **{**ax2, 'manoD': mano((.300, 1.400, .900), (-.8, .4, .2), (-.2, -.6, .8), .3, 'R', polo=(1.0, -.3, -.3))}, cadera=(-.12, -.22, .22), torso=(30, 6, -10), giro=(16, 0, -10), cabeza=(34, 0, 20)); w = B0(capucha=0, gorroK=1, cadera=(0, .02, -.06), torso=(-6, 0, 0), giro=(-2, 0, 0), cabeza=(-8, 0, 0), ojo=1.06, parpadoD=-.12, parpadoI=-.12, cejaD=.30, cejaI=.30, cenoD=-6, cenoI=-6, melena=1.1, orejaD=(-8, 0, 0), orejaI=(-8, 0, 0), boca=16, cola=(44, 0, 0), manoD=mano((.880, 1.520, .660), (.3, .6, .6), (.35, .30, .9), .05, 'R', polo=(1.0, -.4, -.4), pulgar=.05))
    def suma(p, t):
        k = tramo(t, 2.0, 5.95, .6, .06); f = (t - 2.35)/1.20; q = f % 1.0; ent = suave(q/.46) if q < .46 else 1 - suave((q - .46)/.40); so = max(0, math.sin(math.pi*min(1, max(0, (q - .48)/.46)))) if f > 0 else 0; mas(p, torso=(-5*ent*k, 0, 0), respira=3.0*ent*k, panza=.55*ent*k, cabeza=(-6*ent*k, 0, 0), boca=(3 + 5*so)*k, labio=(.8*so*k*(.5 + .5*math.sin(t*70)),)*2, nariz=5*math.sin(t*60)*ent*k)
        merienda(p, t, T_SIE); z = ps(t, 3.58, 3.70)*(1 - ps(t, 6.2, 6.5)); p['post'][:] = 1 - z; p['ov'][0] = 1 - ps(t, 3.52, 3.66)*(1 - ps(t, 6.35, 6.7)); gi = sum(ps(t, 2.35 + 1.2*i + .56, 2.35 + 1.2*i + 1.5) for i in range(3)); p['veleta'][0] = gira(t, T_SIE)*(1 - k) + 360*gi; p['gorroK'][0] = ps(t, .92, 1.00)*(1 - ps(t, 7.28, 7.36)); p['capucha'][0] = 1 - ps(t, .42, .60)*(1 - ps(t, 7.42, 7.62))
    return gesto([(.32, con(P0(), **LI, manoI=FR(-1.180, 2.020, .560, (.30, .60, .60)), cabeza=(4, -3, 0))), (.50, con(cp, capucha=1, manoI=mano((-.360, 2.500, .200), (.60, .60, .20), (.40, -.40, .60), .8, 'R', polo=(1.0, .1, -.5)))), (.95, cp), (1.30, y1), (1.66, con(P0(), **LI, capucha=0, boca=14, cabeza=(-4, 0, 4), parpadoD=.8, parpadoI=.8)), (1.76, con(P0(), capucha=0, boca=8, parpadoD=.8, parpadoI=.8)), (2.22, s), (5.80, s), (6.02, r), (6.12, con(r, cadera=(-.14, -.27, .26), cabeza=(38, 0, 24))), (6.26, w), (6.60, con(w, **LI)), (6.82, con(w, **LI, cabeza=(-4, 44, 0), boca=5, melena=.6)), (7.08, con(w, **LI, cabeza=(-4, -44, 0), boca=0, melena=.3)), (7.32, con(cp, capucha=0, gorroK=1, parpadoD=.35, parpadoI=.35)), (7.54, con(cp, capucha=1)), (7.72, con(P0(), **LI, manoI=FR(-1.200, 2.000, .580, (-.10, .30, .85))))], T_SIE, suma=suma)
def fx_siesta(t, W, pos):
    d = {}
    for i in range(3): s0 = 2.35 + 1.2*i + .56; d.update(soplo(t, s0, s0 + .42, W, pos, .75, .30, dire=W['Cabeza'] @ V(0, -.45, 1)))
    return junta(d, zetas(t, 2.5, 5.7, W, pos, 1.4), admira(t, 6.20, W, pos, .7), polvo(t, 6.10, V(-.9, .05, .8), 5, .9, .5, abre=.5))

T_HAR = 5.2
def _harina():
    """Se empolva la patita en el saco de harina, aplaude, la mira contento… y le pica la nariz."""
    d_ = B0(**LI, manoD=mano((.330, 1.330, .560), (-.6, .3, .7), (.05, -1, -.10), .20, 'R', polo=(1.0, .2, -.3)), cabeza=(30, 24, 0), torso=(14, 10, 0), mirada=(3, -6), manoI=FR()); d2 = con(d_, manoD=mano((.330, 1.240, .560), (-.6, .3, .7), (.05, -1, -.10), .55, 'R', polo=(1.0, .2, -.3))); ap = lambda g: con(d_, cabeza=(20, 4, 0), torso=(8, 0, 0), manoD=mano((.090 + g, 1.480, .900), (.1, .9, -.2), (-.35, .30, 1), .05, 'R', polo=(1.0, -.6, -.3)), manoI=mano((-.090 - g, 1.480, .900), (-.1, .9, -.2), (.35, .30, 1), .05, 'R', polo=(1.0, -.6, -.3)))
    ad = B0(**LI, manoI=FR(), manoD=mano((.440, 1.880, .860), (-.9, .2, -.2), (-.10, 1, .10), .08, 'R', polo=(1.0, -.8, -.1), pulgar=.05), cabeza=(4, 22, 8), cejaD=.12, cejaI=.12, cenoD=-6, cenoI=-6, parpadoD=.40, parpadoI=.40, labio=(.4, .4)); a2 = con(ad, manoD=mano((.440, 1.880, .860), (.9, .2, .2), (-.10, 1, .10), .02, 'R', polo=(1.0, -.8, -.1), pulgar=.05)); k1 = con(ad, cabeza=(-10, 6, 0), torso=(0, 0, 0), boca=12, parpadoD=.70, parpadoI=.70, cenoD=-14, cenoI=-14, cejaD=.2, cejaI=.2, respira=2.0, labio=(0, 0), manoD=mano((.640, 1.500, .760), (-.5, .7, .1), (-.10, .2, 1), .1, 'R', polo=(1.0, -.6, -.2))); k2 = con(k1, cabeza=(-24, 4, 0), torso=(-9, 0, 0), boca=22, respira=3.6, panza=.5, parpadoD=.9, parpadoI=.9, orejaD=(-26, 10, 0), orejaI=(-26, 10, 0))
    ch = con(k1, cabeza=(34, 0, 0), torso=(38, 0, 0), giro=(12, 0, 0), cadera=(0, -.16, -.10), asoma=(.12, -.04), boca=34, parpadoD=1, parpadoI=1, cenoD=16, cenoI=16, cejaD=0, cejaI=0, melena=1.0, orejaD=(-46, 0, 0), orejaI=(-46, 0, 0), manoD=mano((.780, 1.050, .300), (0, .3, .9), (.2, -.9, -.2), .3, 'R', polo=(1.0, 0, -.6)), cola=(46, 0, 0)); ru = B0(**LI, manoI=mano((-.070, 2.020, 1.250), (.4, .8, -.2), (.75, .1, -.3), .75, 'R', polo=(1.0, -.6, .1)), cabeza=(10, 0, 0), parpadoD=.75, parpadoI=.75, cenoD=-6, cenoI=-6)
    def suma(p, t): merienda(p, t, T_HAR, mira=.5*tramo(t, 1.2, 3.0, .3, .3)); z = ps(t, 3.76, 3.84); p['post'][:] = 1 - z*(1 - ps(t, 4.6, 4.95)); p['ov'][0] = 1 - z*(1 - ps(t, 4.65, 5.0)); p['veleta'][0] = gira(t, T_HAR) + 1440*(1 - (1 - min(1, max(0, (t - 3.76)/1.40)))**2.2)
    return gesto([(.50, d_), (.72, d2), (.90, con(d2, manoD=mano((.330, 1.290, .560), (-.6, .3, .7), (.05, -1, -.10), .55, 'R', polo=(1.0, .2, -.3)))), (1.04, d2), (1.30, ap(.20)), (1.42, ap(0)), (1.55, ap(.16)), (1.67, ap(0)), (1.85, ap(.22)), (2.15, ad), (2.45, a2), (2.75, ad), (3.02, k1), (3.22, con(k1, cabeza=(-6, 6, 0), boca=8)), (3.55, k2), (3.70, k2), (3.79, ch), (3.98, ch), (4.35, ru), (4.50, con(ru, manoI=mano((.030, 2.020, 1.250), (.4, .8, -.2), (.75, .1, -.3), .75, 'R', polo=(1.0, -.6, .1)))), (4.62, ru)], T_HAR, suma=suma)
def fx_harina(t, W, pos):
    b = boca_(W, pos, .86, -.10); f = uni(W['Cabeza'] @ V(0, -.15, 1)); d = polvo(t, .78, V(.33, 1.24, .50), 3, .6, .4, abre=.3); [d.update(humo(t, s, V(0, 1.55, 1.02), 5, .85, .8, .30, .55, 9 + i, 3 + 4*i if i == 0 else 7, 'Polvo')) for i, s in enumerate((1.42, 1.67))]
    return junta(d, soplo(t, 3.76, 4.00, W, pos, 1.5, .75), {k: v for i in range(6) for u in ((t - 3.77 - .02*i)/.75,) if 0 < u < 1 for k, v in {f'Polvo{i}': (fijo('ach', t, 3.77, b) + fijo('acf', t, 3.77, f)*2.0*(1 - (1 - u)**2)*(.6 + .1*i) + V(.35*math.sin(i*2.1)*u, .30*u, 0), ry(3*u + i), (.5 + 1.6*u)*nace(u, .08, .5))}.items()}, copos(t, 3.80, b + f*.5, 8, 1.3, 7, 1.1, 0, .4))

T_RAS = 5.0
def _rascar():
    """Le pica la espalda: se rasca con el hacha y la pata se le mueve sola. Después se acuerda de que es un lobo feroz."""
    H = lambda y, z=0: hacha((-.330, 2.560 + y, -.300 + z), (.22, -.96, -.16), (.10, .10, 1), ug=-.10, uq=0, d=(.40, .35, -.75), polo=(1.0, .55, -.2)); a = B0(**H(.06), cabeza=(-6, 8, 12), torso=(4, 6, 6), giro=(0, 8, -3), cadera=(-.08, -.02, 0), parpadoD=.60, parpadoI=.60, cenoD=-10, cenoI=-10, orejaD=(12, 18, 0), orejaI=(12, 18, 0), pieD=pie(.110, 0, .120, 20, 18), pieI=pie(-.020, 0, -.02, 0, -12)); g = con(a, feliz=1, boca=13, lengua=(.95, .75), cabeza=(-13, 10, 18), cejaD=.16, cejaI=.16); st = con(a, **H(.04), feliz=0, parpadoD=-.05, parpadoI=-.05, boca=6, lengua=(.5, .5), cabeza=(0, 0, 0), torso=(2, 0, 0), ojo=1.03, cejaD=.16, cejaI=.16, orejaD=(-4, 0, 0), orejaI=(-4, 0, 0)); co = B0(cabeza=(-4, 0, 0), torso=(-2, 0, 0), cenoD=16, cenoI=16, parpadoD=.42, parpadoI=.42, manoD=mano((.220, 1.900, .980), (-.4, .8, -.2), (-.65, .35, -.1), .85, 'R', polo=(1.0, -.6, .1)), boca=7)
    def suma(p, t):
        k = tramo(t, .95, 3.02, .25, .05); q = math.sin(TAU*t*3.1); y = .075*q*k; p['manoI'][1] += y; mas(p, torso=(1.5*q*k, 0, 1.2*q*k)); z = tramo(t, 1.35, 3.02, .15, .03)*(.5 + .5*math.sin(TAU*t*6.2)); p['pieD'][3] += 34*z; p['pieD'][1] += .05*z; p['cola'][1] += 24*math.sin(TAU*t*3.1)*k; merienda(p, t, T_RAS, mira=.9*tramo(t, 1.2, 3.4, .3, .3), contenta=float(1.5 < t < 3.6)); p['veleta'][0] = gira(t, T_RAS)
    return claves([(0, P0()), (.50, con(a, **hacha((-.700, 2.350, .250), (-.20, .75, -.40), (-.6, .1, .7), ug=-.10, uq=0, d=(.20, .30, .75), polo=(1.0, -.1, -.4)))), (.90, a), (1.35, g), (2.98, g), (3.06, st), (3.42, st), (3.56, con(st, cabeza=(0, 30, 0), mirada=(6, 0))), (3.76, con(st, **hacha((-.860, 2.360, .300), (-.25, .72, -.30), (-.6, .1, .7), ug=-.10, uq=0, d=(.20, .30, .75), polo=(1.0, -.1, -.4)), cabeza=(0, 12, 0))), (4.00, con(B0(), cabeza=(-2, 0, 0))), (4.18, co), (4.28, con(co, boca=0)), (4.38, co), (4.55, con(co, boca=0)), (T_RAS, P0())], suma=suma)
def fx_rascar(t, W, pos): d = {}; [d.update(polvo(t, 1.42 + .1613*2*i, V(.42, .04, .28), 2, .45, .3, base=2*(i % 5), abre=.3)) for i in range(5)]; return junta(d, brillo(t, 4.66, boca_(W, pos, .72, -.18), 0, .5, .25))

T_OLF = 5.4
def _olfatear():
    """Olfatea el aire, sigue el rastro hasta el suelo… y se le para la cola. Le pide silencio a Merienda."""
    a = B0(cabeza=(-18, 18, 0), torso=(0, 6, 0), parpadoD=.55, parpadoI=.55, cejaD=.08, cejaI=.08, cenoD=-6, cenoI=-6); b = con(a, cabeza=(-16, -20, 0), torso=(0, -6, 0)); d_ = B0(**LI, manoI=mano((-.300, .620, 1.080), (.9, .2, 0), (.10, -.40, 1), .1, 'R', polo=(1.0, .2, -.4)), manoD=mano((.420, .560, 1.100), (-.9, .2, 0), (-.10, -.40, 1), .1, 'R', polo=(1.0, .2, -.4)), cadera=(0, -.36, -.18), giro=(28, 0, 0), torso=(40, 0, 0), cabeza=(44, 0, 0), asoma=(.12, -.06), pieD=pie(.120, 0, .200, 0, 20), pieI=pie(-.120, 0, .020, 0, -20), cola=(40, 0, 0), parpadoD=.40, parpadoI=.40); e_ = con(d_, cabeza=(40, 26, 8), torso=(38, 10, 0)); f = con(d_, cabeza=(-6, 0, 0), torso=(30, 0, 0), cadera=(0, -.28, -.12), parpadoD=-.05, parpadoI=-.05, ojo=1.04, orejaD=(-6, 0, 0), orejaI=(-6, 0, 0), cola=(70, 0, -30), cejaD=.2, cejaI=.2, boca=6)
    s = B0(**LI, manoI=mano((-.050, 1.900, 1.280), (-.35, -.15, -.7), (.05, 1, -.10), .55, 'R', polo=(1.0, -.8, .1), pulgar=.9), cabeza=(6, -36, 0), torso=(12, -10, 0), giro=(6, 0, 0), cadera=(0, -.10, 0), labio=(.6, .9), parpadoD=.34, parpadoI=.34, cenoD=6, cenoI=6, cola=(30, 0, 0), mirada=(-4, 2))
    def suma(p, t): o = max(tramo(t, .40, 1.75, .1, .1), tramo(t, 2.15, 3.15, .1, .1)); p['olfatea'][0] = o; p['vuela'][0] = t*3.4; mas(p, nariz=-7*o*max(0, math.sin(TAU*t*4.4)), cabeza=(-1.6*o*math.sin(TAU*t*4.4), 0, 0), respira=.7*o*math.sin(TAU*t*2.2)); p['cola'][1] += 26*math.sin(TAU*t*3.2)*tramo(t, 3.2, 5.0, .15, .3); merienda(p, t, T_OLF, mira=tramo(t, 3.7, 5.0, .2, .3)); p['veleta'][0] = gira(t, T_OLF)
    return claves([(0, P0()), (.45, a), (1.05, a), (1.40, b), (1.70, con(b, **LI)), (2.15, d_), (2.60, e_), (2.95, con(d_, cabeza=(42, -20, -6))), (3.15, d_), (3.28, f), (3.60, f), (3.98, s), (4.60, s), (T_OLF - .30, con(P0(), **LI)), (T_OLF, P0())], suma=suma)
def fx_olfatear(t, W, pos):
    d = {}
    for i in range(4): u = (t - (.50, .95, 2.30, 2.75)[i])/.45; n = en_cab(W, pos, 0, -.08, .84); d.update({f'Copo{2*i + k}': (n + W['Cabeza'] @ V(.05*(2*k - 1), -.02, .45)*(1 - u), ry(4*u), .5*nace(u, .3, .3)) for k in (0, 1)} if 0 < u < 1 else {})
    return junta(d, admira(t, 3.22, W, pos, .6))

T_PAL = 4.8
def _palillo():
    """Usa la punta del hacha de escarbadientes. Tenía un ladrillo."""
    H = lambda dx=0, dy=0: hacha((-.560 + dx, 1.420 + dy, .930), (.36, .90, .22), (-1, .30, .30), ug=.30, uq=.30, d=(.55, .10, .80), polo=(1.0, -.6, -.3)); a = B0(**H(), manoD=mano((.700, 1.190, .150), (.10, .55, -.80), (-.55, -.45, .55), .35, 'R', polo=(1.0, 0, -.55)), cabeza=(-6, -18, -16), torso=(6, -4, 0), boca=26, labio=(.2, 1.0), parpadoD=.50, parpadoI=.20, cenoD=-4, cenoI=12, mirada=(-3, -7), lengua=(0, 0)); b = con(a, **H(.035, .040), cabeza=(-8, -20, -18)); y = con(a, **H(.10, -.10), cabeza=(-12, -6, -4), boca=33, parpadoD=.05, parpadoI=.05, cejaD=.2, cejaI=.2); m_ = B0(cabeza=(12, -30, 0), mirada=(-3, -6), cejaD=.16, cejaI=.04, parpadoD=.18, parpadoI=.40, cenoD=-2, cenoI=10); g = B0(cabeza=(0, 4, -4), labio=(1, 1), parpadoD=.34, parpadoI=.34, cejaD=.10, cejaI=.10)
    def suma(p, t): merienda(p, t, T_PAL, mira=.6*tramo(t, .8, 3.0, .3, .3)); p['veleta'][0] = gira(t, T_PAL)
    K = [(0, P0()), (.60, a)]
    for i in range(4): K += [(.85 + .30*i, b), (1.00 + .30*i, a)]
    return claves(K + [(2.05, con(b, **H(.05, .07))), (2.16, y), (2.42, y), (2.85, m_), (3.30, m_), (3.70, g), (4.10, g), (T_PAL, P0())], suma=suma)
def fx_palillo(t, W, pos):
    d = {}; u = (t - 2.12)/.62; b = fijo('pal', t, 2.12, boca_(W, pos, .62, -.20)); x1 = V(-.70, .09, 1.45)
    if 0 < u < 1: d['Ladrillo0'] = (mz(b, x1, u) + V(0, 1.15*math.sin(math.pi*u)*.55, 0), rx(9*u) @ rz(4*u), 1.0)
    elif 1 <= u < 3.6: q = (t - 2.74)/.22; d['Ladrillo0'] = (x1 + V(.12*min(1, q), .10*math.sin(math.pi*min(1, q)), .10*min(1, q)), ry(.6) @ rx(9 + .42*0), 1.0*(1 - suave((u - 2.9)/.6)))
    return junta(d, brillo(t, 2.12, b, 0, .9, .25), polvo(t, 2.74, x1, 4, .7, .4, abre=.4), brillo(t, 3.78, boca_(W, pos, .72, -.18), 1, 1.0, .4))
ESTELAS = {}

# ------------------------------------------------------------------------------ armarlo todo
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    II = ('I', 'I')
    def T_(f, T):
        def g(t): e.tic = t; return f(t)
        return g
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, 'I'), ('Guardia_loop', T_GUA, p_guardia, None, 30, 'G'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 60, '-'), ('Trotar_loop', T_TRO, p_trotar, None, 60, '-'), ('Avanzar_loop', T_AVA, p_avanzar, None, 30, '-'),
         ('Toc_toc', T_TOC, _toc(), fx_toc, 30, II), ('Para_despues', T_DES, _despues(), fx_despues, 30, II), ('Cuento', T_CUE, _cuento(), fx_cuento, 30, II), ('Siesta', T_SIE, _siesta(), fx_siesta, 30, II), ('Harina', T_HAR, _harina(), fx_harina, 30, II), ('Rascarse', T_RAS, _rascar(), fx_rascar, 30, II), ('Olfatear', T_OLF, _olfatear(), fx_olfatear, 30, II), ('Palillo', T_PAL, _palillo(), fx_palillo, 30, II)]
    try: import lobo_feroz_pelea as K; L += K.clips()
    except ImportError: pass
    def con_humo(f, T, corta):
        """El humo de la chimenea sigue siempre; lo demás se apaga antes de que termine la animación (corta): nada queda en el aire."""
        h = humito(T)
        if f is None: return h
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15) if corta else 1.0
            if k < 1: d = {n: (x, R, np.asarray(s, float)*k) for n, (x, R, s) in d.items()}
            return junta(h(t, W, pos), d)
        return g
    return [(n, T, T_(f, T), con_humo(fx, T, not n.endswith('_loop') and n != 'Muerte'), fps, u) for n, T, f, fx, fps, u in L]

class Tieso:
    """Para las estelas basta el esqueleto, sin tela ni pelo."""
    def __init__(s, e): s.e = e
    def reinicia(s): pass
    def paso(s, p, dt): return s.e.resolver(p)

_G = {}
def _hornea(nombres):
    """Hornea un grupo de clips en otro proceso; devuelve [(nombre, duración, cuadros, fps)]."""
    m, R = _G['m'], _G['R']; e = esqueleto(m, R); E_['e'] = e; ine = inercia(m, e, R); base = _G['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in nombres:
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); _FI.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, _G['escala'], sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if n == 'Muerte' and 'Derrotado_loop' in _G['faltan']: _, T2, f2, fx2, fps2, _ = T_['Derrotado_loop']; m.clips.clear(); q = hornear(m, e, ine, 'Derrotado_loop', T2, f2, fps2, fx2, _G['escala'], sigue=True, calienta=T2*2); out.append(('Derrotado_loop', T2, q, fps2))
    return out
def animar(m, R, escala, solo=None, guarda=None):
    """solo: hornea nada más que esos clips (y los dos reposos, de donde salen todos). guarda: archivo donde dejar los reposos ya horneados, para probar más rápido."""
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m)
    try: import lobo_feroz_pelea as K; K.estelas(m, e, solo); e = esqueleto(m, R); E_['e'] = e
    except ImportError: pass
    todos = [(q[0], q[1]) for q in clips(e, R)]; BA = ['Idle_loop', 'Guardia_loop']; falta = [(n, T) for n, T in todos if solo is None or n.replace('_loop', '') in solo or n in BA]; _G.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta}); R0 = None
    if guarda and os.path.exists(guarda): R0 = pickle.load(open(guarda, 'rb'))
    if R0 is None:
        R0 = {n: (T, z, fps) for n, T, z, fps in _hornea(BA)}
        if guarda: pickle.dump(R0, open(guarda, 'wb'))
    e = esqueleto(m, R); E_['e'] = e; ine = inercia(m, e, R)
    for n, (T, z, fps) in R0.items(): _G['base'][n[0]] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in z[0].items() if k in ine.sueltas}
    m.clips.clear(); g = [[], []]; w = [0, 0]
    for n, T in sorted(falta, key=lambda q: -q[1]):
        if n in BA or (n == 'Derrotado_loop' and 'Muerte' in _G['faltan']): continue
        i = w.index(min(w)); g[i].append(n); w[i] += T + (1.2 if not n.endswith('_loop') else 4.0)
    with multiprocessing.get_context('fork').Pool(2) as po: H = {n: (T, z, fps) for L in po.map(_hornea, [q for q in g if q]) for n, T, z, fps in L}
    H.update(R0)
    for n, T in falta: T, z, fps = H[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e

def posar(m, e, ine, nombre, p, dura=1.6, viento=None):
    """Una postura quieta con la tela y el pelo ya asentados. viento: cuánto sopla, para que la capa quede volando."""
    ine.reinicia(); q = con() if p is None else p
    for i in range(int(dura*120)):
        e.tic = i/120
        if viento: q['viento'][0] = viento*suave(i/120/dura*1.4)
        o, W, pos = ine.paso(q, 1/120)
    for v in o.values():
        if 't' in v: v['t'] = np.asarray(v['t'], float)*E_['R'].ESCALA
    m.clip(nombre, .1, lambda t, o=o: o, 30); return o, W, pos
def preparar(m, R): e = esqueleto(m, R); E_.update(e=e, R=R, m=m); ine = inercia(m, e, R); return e, ine
