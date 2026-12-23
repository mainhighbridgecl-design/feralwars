"""Animaciones del Gallo Espartano. El esqueleto y lo que se mueve solo (tela, plumas, cola) están en gallo_espartano_huesos.py.

Es un general viejo de gallinero: tranquilo camina con el pecho afuera y el casco abierto, pasándoles revista a sus pollitos; en cuanto hay
pelea, el casco se cierra de un golpe y no queda más que la mirada. Pero abajo del bronce sigue siendo un gallo (y un papá): picotea un maíz
cuando cree que nadie lo ve y guarda por dentro del escudo el dibujo que le hicieron.

Los gestos salen y vuelven a Idle; los ataques, a Guardia_loop. Medidas en unidades del modelo (por ESCALA para el mundo).
"""
import math, multiprocessing, os, pickle, random
import numpy as np
from prismas import *
from bipedo import *
from gallo_espartano_huesos import *
import bipedo
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido, brillo

E_ = {}
BASE = dict(cadera=(0, -.010, 0), giro=(0, 8, 0), torso=(-3, 0, 0), cabeza=(-1, -4, 0), parpadoD=.30, parpadoI=.33, cenoD=12, cenoI=12, cejaD=0, cejaI=0, pieD=pie(.045, 0, .120, 0, 20), pieI=pie(-.030, 0, -.060, 0, -16), manoD=mano((.60, 1.12, .26), (0, 1, 0), (.1, -.5, .8)), manoI=mano((-.62, 1.34, .24), (0, 1, 0), (0, 0, 1)), **PROPIO)
con, mas, claves = posturas(BASE, AT)
Z17 = [0]*17
def mm(x=0, y=0, z=0): return (x, y, z, *[0]*14)                                                                      # corre una mano sin girarla

# ------------------------------------------------------------------------------ manos: la lanza y el escudo se piden por donde tienen que quedar
def lanza(Q, eje, d=(0, 0, 1), u=0.0, w='R', polo=(.75, -.60, -.45), inv=False):
    """La mano de la lanza puesta para que el punto u de la lanza quede en Q, con la punta hacia `eje`. d: hacia dónde siguen los dedos.
    inv: agarre por arriba del hombro (usar con arma=180)."""
    e = E_['e']; eje = uni(np.array(eje, float)); a = -eje if inv else eje; RM = M_(a, cruz(np.array(d, float), a)) @ e.ma['I']['M'].T; return mano(np.array(Q, float) - eje*u - RM @ e.agarre, a, d, 1.0, w, polo)
def escu(c, n, f, polo=None, a=None, recto=1.0, w='R'):
    """El escudo con el centro en c, mirando hacia n, y el antebrazo a lo largo de f (del codo a la mano)."""
    n, f = uni(np.array(n, float)), uni(np.array(f, float)); f = uni(f - n*np.dot(f, n)); a = (Y1 - f*f[1] if abs(f[1]) < .92 else -n) if a is None else np.array(a, float); return dict(manoD=mano(np.array(c, float) + f*.205 - n*.075, a, f, 1.0, w, tuple(-f - V(0, .22, 0)) if polo is None else polo), escudo=tuple(n), recto=recto)

ESC_IDLE = dict(c=(.735, 1.20, .30), n=(.62, .04, .78), f=(-.10, -.80, .55), polo=(1.0, -.20, -.60)); ESC_GUA = dict(c=(.335, 1.430, .585), n=(.16, .04, 1.0), f=(-1, .02, .16), polo=(1.0, -.50, -.20))
def B0(**k): return con(**{**dict(manoI=lanza((-.640, 1.355, .250), (-.02, 1, .03), (.25, -.10, 1)), casco=(0, 0)), **escu(**ESC_IDLE), **k})
def GU(**k):
    """En guardia: casco cerrado, escudo adelante, la lanza por encima del hombro."""
    return con(**{**dict(cadera=(0, -.085, .010), giro=(5, -30, 0), torso=(6, -4, 0), cabeza=(-6, 30, 0), parpadoD=.34, parpadoI=.34, cenoD=20, cenoI=20, casco=(1, 1), golilla=.22, pieD=pie(.010, 0, .330, 0, 4), pieI=pie(-.070, 0, -.270, 10, -44), arma=180, manoI=lanza((-.560, 2.060, -.060), (.17, -.22, 1), (-.10, 1, .10), inv=True, polo=(1.0, -.30, -.40)), cola=(8, 10, 0)), **escu(**ESC_GUA), **k})
def CA(**k):
    """El canto del alba: pecho afuera, alas abiertas de par en par (adentro llevan el amanecer), golilla de sol y la cresta en llamas."""
    D = mano((1.110, 1.800, .060), (0, .96, -.26), (.96, .22, .10), 1.0, 'R', polo=(1, -.42, -.55)); return con(**{**dict(cadera=(0, .010, .020), giro=(-3, 0, 0), torso=(-9, 0, 0), cabeza=(-15, 0, 0), boca=34, parpadoD=.36, parpadoI=.36, cenoD=18, cenoI=18, cejaD=.10, cejaI=.10, casco=(0, 0), golilla=1.0, llamas=(1,)*7, pieD=pie(.075, 0, .080, 0, 24), pieI=pie(-.075, 0, .030, 0, -26), manoD=D, manoI=lanza((-1.150, 1.790, .070), (-.06, 1, .05), (-.96, .16, .16), polo=(1, -.42, -.55)),
        alaD=(1, .06, -1, .02, .55), alaI=(1, .06, -1, .02, .55), escudo=(.15, .10, -1.0), recto=0.0, cola=(16, 34, 0), barba=8, respira=2.4, penacho=(8, 6)), **k})
def ES(**k):
    """La estocada: todo el cuerpo detrás de la punta."""
    return con(**{**dict(cadera=(.02, -.200, .260), giro=(12, 26, 0), torso=(12, 14, 0), cabeza=(-12, -30, 0), boca=22, parpadoD=.22, parpadoI=.22, cenoD=24, cenoI=24, casco=(1, 1), golilla=.75, brasas=1.0, pieD=pie(.060, 0, .620, 0, 8), pieI=pie(-.120, 0, -.420, 34, -30), manoI=lanza((-.180, 1.500, 1.120), (.05, -.05, 1), (.10, .10, .60), polo=(.9, -.5, -.6)), manoD=mano((.700, 1.270, .040), (.10, .9, .10), (.05, -.3, 1), 1.0, 'R', polo=(.45, .15, -1)), escudo=(1, .10, .25), recto=1.0, cola=(18, 22, -10)), **k})

# ------------------------------------------------------------------------------ quieto
T_IDLE = 7.0
def p_idle(t):
    """De guardia frente al gallinero: respira hondo, mira a un lado y al otro, golpea dos veces el suelo con la lanza. El recluta aprovecha para asomarse."""
    T = T_IDLE; b = aire(t, T/2); s = seno(t, T); p = B0(); par = max(campana(t, c, .11) for c in (.75, 2.05, 3.60, 3.86, 5.90)); toc = max(campana(t, 4.62, .20), campana(t, 4.98, .20)); mira = tramo(t, 2.30, 3.45, .30, .24)
    cab = curva([(0, -4), (.55, -5), (.95, 24), (1.95, 26), (2.35, -16), (3.40, -18), (3.80, -34), (4.40, -34), (5.20, -30), (5.65, 6), (6.5, 0), (7, -4)], t)
    mas(p, cadera=(-.012 + .012*s, .012*b - .006, 0), giro=(0, 1.0*s, -1.2 - 1.2*s), torso=(-2.4*b + .8, cab*.10, 1.4*s), cabeza=(-1.2*b + 25*mira, cab + 4, 2.2*s - 5*mira), respira=1.3*b - .25, mirada=(5*math.sin(TAU*t/T*2 + 1)*(1 - mira) - 3*mira, -3 - 7*mira), parpadoD=.62*par - .05*mira, parpadoI=.62*par - .05*mira, cenoD=-7*mira, cenoI=-7*mira, cejaD=.10*mira, cejaI=.10*mira, manoI=mm(0, .085*toc, 0), manoD=mm(.004*s, .010*b, 0), tapa=.90*tramo(t, 1.55, 3.10, .22, .10), ojosH=(26*math.sin(TAU*(t - 1.55)*.9), 6), cola=(2.0*b, 0, 3*s), golilla=.03*b)
    return p
T_GUA = 2.0
def p_guardia(t):
    """En combate: rebota apenas sobre las patas, la punta de la lanza dibuja un círculo chico buscando el hueco."""
    a = TAU*t/T_GUA; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.012*w, -.022*b, .008*w), giro=(0, 1.6*w, 0), torso=(1.8*b, 0, 1.0*w), cabeza=(-1.8*b, -1.2*w, 1.4*w), respira=.9*b, manoI=(.014*w, .020*b, -.020*b, .02*w, 0, .02*math.cos(a), *[0]*11), manoD=mm(.006*w, -.016*b, .012*b), golilla=.06*b, cola=(2*b, 2*b, 3*w), parpadoD=.6*campana(t, 1.36, .09), parpadoI=.6*campana(t, 1.36, .09)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = 1.24, .27
def cuello(u):
    """El paso de gallina: la cabeza se queda quieta en el aire mientras el cuerpo avanza y después se adelanta de un tirón."""
    u %= 1.0; return mz(.060, -.050, u/.66) if u < .66 else mz(-.050, .060, suave((u - .66)/.34))
def p_caminar(t):
    """Marcha de general: rodillas altas, la lanza de bastón y la cabeza que no puede dejar de ser de gallina."""
    u = t/T_CAM; a = TAU*u; s, c = math.sin(a), math.cos(a); p = B0(); h = .5 - .5*math.cos(2*a); v = (u + .06) % 1.0; k = v/.60 if v < .60 else 1 - (v - .60)/.40; y = 0 if v < .60 else .15*math.sin(math.pi*(v - .60)/.40); z = .30 - .52*k
    p['pieD'][:] = pie_ciclo(u, A_CAM, .30, .60, 30, 0, .015, 10, 12); p['pieI'][:] = pie_ciclo(u + .5, A_CAM, .30, .60, 30, 0, -.015, -10, 12); p['manoI'][:] = lanza((-.660, 1.355 + y, z), (-.02, 1, .10 - .24*(k - .5)), (.25, -.10, 1))
    mas(p, cadera=(.026*math.cos(a + .5), .016*h - .035, 0), giro=(3, -8 + 6*c, 3.0*math.sin(a + .5)), torso=(-3, -8*c, -2.4*math.sin(a + .5)), cabeza=(-1, 4, -1.6*s), respira=.4*h, manoD=mm(0, .022*h, .05*c), asoma=(cuello(2*u + .25), 0), cola=(4 + 3*h, 4, 9*c), viento=.9, barba=6*math.sin(2*a), parpadoD=.5*campana(t, .62, .08), parpadoI=.5*campana(t, .62, .08)); return p
T_COR, A_COR = .72, .40
def p_correr(t):
    """La carga: agachado detrás del escudo, la lanza por delante y la capa volando."""
    u = t/T_COR; a = TAU*u; s, c = math.sin(a), math.cos(a); h = .5 - .5*math.cos(2*a + .7); p = GU(giro=(14, -10, 0), torso=(10, 0, 0), cabeza=(-20, 10, 0), arma=0, manoI=lanza((-.600, 1.330, .150), (.10, .04, 1), (.16, -.20, 1), polo=(.8, -.2, -1)), **escu((.300, 1.500, .640), (.12, .10, 1), (-1, .05, .12)), golilla=.45, cola=(20, 6, 0), boca=8)
    p['pieD'][:] = pie_ciclo(u, A_COR, .36, .42, 50, 6, .010, 4, 30); p['pieI'][:] = pie_ciclo(u + .5, A_COR, .36, .42, 50, 6, -.010, -4, 30)
    mas(p, cadera=(.020*c, .075*h - .040, 0), giro=(0, 9*c, 3*s), torso=(0, -13*c, -3*s), cabeza=(0, 4*c, 0), manoD=mm(.02*c, .03*h, 0), manoI=mm(0, .05*h, -.07*c), asoma=(.7*cuello(2*u + .1), 0), viento=5.2, cola=(0, 0, 8*c), respira=.6*h); return p
T_AVA, A_AVA = 1.10, .19
def p_avanzar(t):
    """Paso de falange: el escudo no se mueve, los pies van de a uno, pesados."""
    u = t/T_AVA; a = TAU*u; c = math.cos(a); h = .5 - .5*math.cos(2*a); p = GU(giro=(6, -18, 0), cabeza=(-8, 18, 0)); p['pieD'][:] = pie_ciclo(u, A_AVA, .13, .62, 16, 0, .010, 4, 6); p['pieI'][:] = pie_ciclo(u + .5, A_AVA, .13, .62, 16, 0, -.030, -22, 6); mas(p, cadera=(.018*c, -.018*h, 0), giro=(0, 3*c, 1.5*math.sin(a)), torso=(2*h, -3*c, 0), respira=.7*h, manoI=mm(0, .02*h, .03*c), manoD=mm(0, -.014*h, .02*h), viento=.8, golilla=.10*h, cola=(0, 0, 5*c)); return p

# ------------------------------------------------------------------------------ ayudas de los efectos
def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
_FI = {}
def fijo(n, t, t0, x):
    """Dónde estaba x en el segundo t0: el destello del golpe se queda ahí aunque la lanza se vuelva."""
    if t <= t0 + .010 or n not in _FI: _FI[n] = np.asarray(x, float).copy()
    return _FI[n]
def parada(p, x, y, z, ax=(-.04, 1, .02)):
    """La lanza que se queda parada sola, con la hoja mirando para donde miraba en la mano (postura p): lo que va en lanL."""
    e = E_['e']; _, W, _ = e.resolver(p); a0 = e.ma['I']['a']; ax = uni(np.array(ax, float)); s = cruz(ax, Z_); B = M_(ax, cruz(uni(s), ax)) @ M_(a0, cruz(V(1, 0, 0), a0)).T; Q = B.T @ W['Lanza']; return (1, x, y, z, *ax, math.degrees(math.atan2(Q[0, 2], Q[0, 0])))
def nace(u, a=.18, b=.30): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))         # crece, se queda y se va
def en_l(W, pos, u): e = E_['e']; return pos['Lanza'] + W['Lanza'] @ (Y1*u)                                          # un punto de la lanza: PUNTA_L es la punta, REGATON el otro extremo
def centro_e(W, pos): return pos['Escudo'].copy()
def boca_(W, pos): return pos['Cabeza'] + W['Cabeza'] @ V(0, .12, .50)
def aro_(t, t0, c, r1, dura=.5, r0=.15, nom='Onda', alto=1.0): u = (t - t0)/dura; r = mz(r0, r1, 1 - (1 - u)**2.2) if 0 < u < 1 else 0; return {nom: (np.asarray(c, float), I3, V(r, max(.03, alto*(1 - u)**1.2), r))} if 0 < u < 1 else {}
def grieta(t, t0, c, e=1.0, dura=1.1, gi=0.0): u = (t - t0)/dura; return {'Grieta': (np.asarray(c, float), ry(gi), V(1, 1 - .7*u, 1)*e*min(1, u*14)*(1 if u < .7 else suave((1 - u)/.3)))} if 0 < u < 1 else {}
def esquirlas(t, t0, c, v=(0, 1, 1), n=10, base=0, dura=.42, abre=2.4, fuerza=1.0, sem=3, e=1.0):
    """Chispas que saltan del golpe y caen."""
    az = random.Random(sem); d = {}; u = t - t0
    if 0 < u < dura:
        for i in range(n):
            w = np.asarray(v, float)*fuerza + V(az.uniform(-1, 1), az.uniform(-.5, 1), az.uniform(-1, 1))*abre; x = np.asarray(c, float) + w*u - V(0, bipedo.G_*.5*u*u, 0); vv = w - V(0, bipedo.G_*u, 0)
            if x[1] > .02: d[f'Esquirla{base + i}'] = (x, lleva(Z_, uni(vv)), e*nace(u/dura, .06, .45)*az.uniform(.6, 1.25))
    return d
def plumas(t, t0, c, n=6, dura=1.5, sem=4, v=1.0, base=0, sube=.45):
    """Plumas que se sueltan y bajan meciéndose."""
    az = random.Random(sem); d = {}
    for i in range(n):
        a, r, dl = az.uniform(0, TAU), az.uniform(.4, 1.0)*v, az.uniform(0, .10); u = (t - t0 - dl)/dura
        if 0 < u < 1: q = 1 - (1 - min(1, u*3))**2; d[f'Plumon{base + i}'] = (np.asarray(c, float) + V(math.cos(a)*r*q + .10*math.sin(9*u + a), sube*q - 1.1*u*u + .05*math.sin(12*u), math.sin(a)*r*q), ry(a + 2*math.sin(5*u)) @ rx(.7*math.sin(8*u + a)) @ rz(3*u), nace(u, .06, .2)*az.uniform(.8, 1.3))
    return d
def grito(t, L, W, pos, e=1.0, dura=.55):
    """Aros de voz que salen del pico: L = segundos en que sale cada uno."""
    d = {}
    for i, t0 in enumerate(L):
        u = (t - t0)/dura
        if 0 < u < 1: f = uni(W['Cabeza'] @ V(0, .16, 1)); d[f'Grito{i % 3}'] = (boca_(W, pos) + f*(.10 + 1.5*u)*e, lleva(Z_, f) @ rz(.5*u + i), V(1, 1, .7)*e*(.35 + 2.0*u)*(1 if u < .55 else suave((1 - u)/.45)))
    return d
def admira(t, t0, W, pos, dura=.75): u = (t - t0)/dura; return {'Admira': (pos['Cabeza'] + V(.10, .98 + .06*math.sin(math.pi*min(1, u*3)), .05), rz(-.12), nace(u, .12, .2)*(1.25 + .45*campana(u, .12, .12)))} if 0 < u < 1 else {}
def punzada(t, t0, x, eje, e=1.0, dura=.16): u = (t - t0)/dura; f = uni(np.array(eje, float)); return {'Punzada': (np.asarray(x, float) + f*.25*u, lleva(Z_, f) @ rz(u), V(1 - .5*u, 1 - .5*u, .8 + .5*u)*e*nace(.08 + .92*u, .10, .55))} if 0 < u < 1 else {}
def brasitas(t, t0, t1, donde, n=10, sube=.9, e=1.0, sem=6):
    """Chispitas de fuego que suben mientras algo arde. donde(i) -> de dónde sale."""
    az = random.Random(sem); d = {}
    for i in range(n):
        T, f = az.uniform(.55, .95), az.random(); u = ((t - t0)/T + f) % 1.0; k = tramo(t, t0, t1, .15, .3)
        if k > .02 and t0 < t < t1: x = np.asarray(donde(i), float); d[f'Brasita{i}'] = (x + V(.10*math.sin(7*u + i), sube*u, .08*math.cos(6*u + i*2) - .20*u), ry(5*u), e*k*nace(u, .15, .5)*az.uniform(.7, 1.3))
    return d
def puntas(pos, i): return pos[f'Cresta{i % 7}'] + V(0, .22, 0)

# ------------------------------------------------------------------------------ gracias
T_REV = 6.4
def _revista():
    """Pasa revista a la tropa: mira la fila entera, descubre al que se durmió, golpea el suelo con la lanza y asiente."""
    a = B0(cabeza=(20, 40, 0), torso=(4, 16, 0), giro=(0, 14, 0), mirada=(6, -6), parpadoD=.36, parpadoI=.36); b = con(a, cabeza=(24, -10, 0), torso=(5, -4, 0), giro=(0, 0, 0), mirada=(-4, -7)); c_ = con(a, cabeza=(27, -44, 0), torso=(9, -20, 0), giro=(2, -4, 0), mirada=(-6, -8)); d = con(c_, cabeza=(30, -46, -9), torso=(16, -20, 0), cadera=(0, -.04, .03), cejaD=.16, cejaI=.02, cenoD=2, cenoI=16, parpadoD=.20, parpadoI=.44)
    up = con(d, manoI=lanza((-.640, 1.600, .260), (-.02, 1, .03), (.25, -.10, 1)), torso=(-3, -14, 0), cabeza=(20, -44, 0), cadera=(0, .01, 0)); dn = con(d, manoI=lanza((-.640, 1.345, .260), (-.02, 1, .03), (.25, -.10, 1)), torso=(12, -18, 0), cadera=(0, -.05, .02), cabeza=(24, -44, 0), boca=26, cenoD=20, cenoI=20, golilla=.35); f = con(d, torso=(0, -8, 0), cadera=(0, 0, 0), cabeza=(12, -34, 0), cenoD=8, cenoI=8, parpadoD=.40, parpadoI=.40)
    return claves([(0, P0()), (.70, a), (1.25, con(a, cabeza=(23, 34, 0))), (1.75, b), (2.15, con(b, cabeza=(26, -14, 0))), (2.55, c_), (3.05, d), (3.60, d), (3.92, up), (4.06, dn), (4.30, con(dn, boca=0)), (4.80, f), (5.05, con(f, cabeza=(22, -34, 0), parpadoD=.75, parpadoI=.75)), (5.30, con(f, cabeza=(10, -34, 0))), (T_REV, P0())])
def fx_revista(t, W, pos): x = V(-.66, .02, .27)*V(1, 1, 1); return junta(polvo(t, 4.05, x + V(0, .05, 0), 6, 1.2, .5, abre=.5), aro_(t, 4.05, x, .75, .4, .1), grito(t, (4.06,), W, pos, .55, .4))

T_LUS = 5.6
def _lustrar():
    """Se mira en el escudo: le echa el aliento, lo frota con el ala y se arregla la cresta. Vanidoso como él solo."""
    E1 = escu((.300, 1.560, .640), (-.10, .28, -1.0), (-.30, .95, .02), polo=(1, -.6, -.3), recto=0.0); a = B0(**E1, cabeza=(14, 14, 0), torso=(2, 10, 0), giro=(0, 6, 0), mirada=(2, -3), manoI=lanza((-.600, 1.355, .16), (-.03, 1, .02), (.25, -.10, 1))); h = con(a, cabeza=(18, 14, 0), asoma=(.05, -.01), boca=26, parpadoD=.6, parpadoI=.6, torso=(7, 10, 0))
    PA = parada(a, -.72, 1.355, .20, (-.05, 1, -.04)); fr = lambda x, y: con(a, manoI=mano((x, y, .43), (-.2, .3, -.9), (.75, .55, .30), .12, 'R', polo=(1, -.7, .1), pulgar=.4), lanL=PA, cabeza=(16, 12, 5), torso=(6, 12, 0), parpadoD=.44, parpadoI=.44)
    v = con(a, cabeza=(4, 26, 9), cejaD=.16, cejaI=0, cenoD=0, cenoI=8, parpadoD=.18, parpadoI=.50, torso=(-4, 8, 0)); pe = con(v, manoI=mano((-.330, 2.330, .070), (.35, .05, .90), (.62, .74, .10), .35, 'R', polo=(1, .1, -.5), pulgar=.5), lanL=PA, cabeza=(6, 18, -8)); gu = con(v, cabeza=(0, 22, 4), parpadoI=.95, cejaD=.20)
    K = [(0, P0()), (.65, a), (.95, h), (1.35, h), (1.60, con(a, lanL=PA, manoI=mano((-.40, 1.30, .46), (-.2, .3, -.9), (.75, .55, .30), .2, 'R', polo=(1, -.7, .1))))]
    for i in range(6): an = i*1.9; K.append((1.80 + .16*i, fr(-.02 + .12*math.cos(an), 1.60 + .12*math.sin(an))))
    return claves(K + [(3.05, v), (3.35, pe), (3.62, con(pe, manoI=mano((-.300, 2.350, -.100), (.35, .05, .90), (.62, .70, -.20), .35, 'R', polo=(1, .1, -.5), pulgar=.5))), (3.90, pe), (4.25, gu), (4.62, con(v, manoI=lanza((-.64, 1.355, .24), (-.02, 1, .03), (.25, -.10, 1)))), (T_LUS, P0())])
def fx_lustrar(t, W, pos):
    c = centro_e(W, pos); n = -(W['Escudo'] @ E_['R'].EJE_E[2]); d = brillo(t, 2.80, c + W['Escudo'] @ V(-.18, .20, 0) + n*.10, 0, 1.5, .5); d.update(brillo(t, 4.28, pos['OjoI'] + W['Cabeza'] @ V(-.05, .06, .16), 1, .8, .35)); u = (t - 1.0)/.55
    if 0 < u < 1: d.update({f'Polvo{i}': (boca_(W, pos) + mz(V(0, 0, 0), c - boca_(W, pos), u*.8) + V(.05*math.sin(i*2 + 5*u), .05*math.cos(i*3 + 4*u), 0), ry(3*u + i), .42*nace(u, .3, .5)*(.6 + .8*u)) for i in range(3)})
    return d

T_DIB = 7.0
def _dibujo():
    """El secreto: se asegura de que nadie mire, da vuelta el escudo y se queda viendo el dibujo. Una lágrima. ¿Quién anda ahí? Nadie vio nada."""
    a = B0(cabeza=(2, -46, 0), torso=(0, -12, 0), mirada=(-7, 0), parpadoD=.40, parpadoI=.40); b = con(a, cabeza=(2, 44, 0), torso=(0, 12, 0), mirada=(7, 0)); E1 = escu((.270, 1.500, .660), (-.12, .42, -1.0), (-.92, -.05, .10), polo=(1, -.7, -.2), recto=0.0)
    m_ = con(B0(**E1), cabeza=(30, 12, 0), torso=(8, 8, 0), giro=(0, 4, 0), mirada=(1, -7), cenoD=-8, cenoI=-8, cejaD=.18, cejaI=.18, parpadoD=.34, parpadoI=.34, casco=(0, 0)); n = con(m_, cabeza=(33, 14, -10), parpadoD=.46, parpadoI=.46, cenoD=-12, cenoI=-12, cadera=(0, -.02, 0)); s = con(n, torso=(2, 8, 0), respira=2.0, cabeza=(28, 12, -8), parpadoD=1, parpadoI=1)
    x = B0(cabeza=(-6, -30, 0), torso=(-6, -6, 0), cadera=(0, .03, 0), ojo=1.05, parpadoD=.02, parpadoI=.02, cejaD=.22, cejaI=.22, cenoD=0, cenoI=0, golilla=.5, boca=12); y = B0(cabeza=(-7, 2, 0), torso=(-7, 0, 0), cenoD=20, cenoI=20, parpadoD=.42, parpadoI=.42, respira=1.6)
    return claves([(0, P0()), (.45, a), (.85, a), (1.15, b), (1.55, b), (2.15, m_), (2.75, m_), (3.30, n), (4.00, n), (4.35, s), (4.80, con(n, parpadoD=.60, parpadoI=.60)), (5.10, n), (5.24, x), (5.60, x), (5.85, y), (6.20, con(y, boca=18)), (6.32, y), (T_DIB, P0())])
def fx_dibujo(t, W, pos):
    d = {}; u = (t - 3.95)/1.0
    if 0 < u < 1: d['Lagrima'] = (pos['OjoI'] + W['Cabeza'] @ (V(-.030, -.05, .115) + V(-.012, -.16, .010)*suave(min(1, u*1.5))) - V(0, 1.1*max(0, u - .62)**2*2.4, 0), I3, nace(u, .3, .12)*1.05)
    return junta(d, admira(t, 5.16, W, pos, .6), brillo(t, 4.98, pos['OjoI'] + W['Cabeza'] @ V(-.03, -.17, .15), 0, .5, .3))

T_MAI = 5.2
def _maiz():
    """Un grano de maíz en el suelo. El general se resiste. El gallo, no."""
    a = B0(cabeza=(34, 6, 0), torso=(4, 4, 0), mirada=(0, -8), parpadoD=.05, parpadoI=.05, cenoD=0, cenoI=0, cejaD=.15, cejaI=.15); b = B0(cabeza=(-4, -40, 0), torso=(-3, -8, 0), mirada=(-6, 0)); c_ = B0(cabeza=(-4, 38, 0), torso=(-3, 8, 0), mirada=(6, 0)); up = B0(cadera=(0, -.10, -.06), torso=(38, 0, 0), giro=(18, 0, 0), cabeza=(56, 0, 0), manoI=lanza((-.700, 1.36, .30), (-.06, 1, -.06), (.25, -.10, 1)), **escu((.86, 1.18, .10), (.8, .1, .4), (0, -.75, .6), polo=(1, 0, -.6)), pieD=pie(.060, 0, .140, 0, 22), pieI=pie(-.045, 0, .020, 0, -18), parpadoD=.12, parpadoI=.12, cola=(34, 14, 0), cenoD=0, cenoI=0)
    dn = con(up, cadera=(0, -.47, -.16), torso=(54, 0, 0), giro=(40, 0, 0), cabeza=(112, 0, 0), boca=16, parpadoD=.5, parpadoI=.5, asoma=(.05, .02), cola=(52, 20, 0), manoI=lanza((-.700, 1.00, .34), (-.06, 1, -.06), (.25, -.10, 1)), desliza=.36, **escu((.86, .86, .10), (.8, .1, .4), (0, -.75, .6), polo=(1, 0, -.6))); md = con(up, cadera=(0, -.30, -.12), torso=(46, 0, 0), giro=(30, 0, 0), cabeza=(84, 0, 0), manoI=lanza((-.700, 1.18, .32), (-.06, 1, -.06), (.25, -.10, 1)), desliza=.18); q = con(up, cabeza=(20, 0, 0), torso=(26, 0, 0), giro=(12, 0, 0), parpadoD=-.02, parpadoI=-.02, ojo=1.05, cejaD=.22, cejaI=.22, boca=6); e_ = B0(cabeza=(-8, 0, 0), torso=(-7, 0, 0), cenoD=20, cenoI=20, parpadoD=.44, parpadoI=.44, respira=1.5)
    return claves([(0, P0()), (.50, a), (1.10, a), (1.30, b), (1.55, b), (1.75, c_), (2.00, c_), (2.22, up), (2.42, dn), (2.54, md), (2.68, dn), (2.80, md), (2.94, dn), (3.12, up), (3.26, q), (3.62, q), (3.72, con(q, cabeza=(18, -36, 0), mirada=(-6, 0))), (3.92, con(q, cabeza=(18, 34, 0), mirada=(6, 0))), (4.30, e_), (4.62, con(e_, boca=16)), (4.75, e_), (T_MAI, P0())])
def fx_maiz(t, W, pos):
    d = {}; G = (2.42, 2.68, 2.94); X_ = (V(.02, .035, .98), V(-.10, .035, 1.02), V(.09, .035, .95))
    for i in range(3):
        if t < G[i] + .02: d[f'Maiz{i}'] = (X_[i], rx(1.2) @ ry(i), 1.15*suave(min(1, max(.01, t/.25))))
        else:
            u = (t - G[i] - .02)/.22
            if u < 1: d[f'Maiz{i}'] = (mz(X_[i], boca_(W, pos) - V(0, .10, 0), u), rx(4*u), 1.15*(1 - u))
        d.update(polvo(t, G[i], X_[i], 3, .5, .3, base=3*i, abre=.3))
    return d

T_ESB = 4.0
def _escarbar():
    """Escarba el corral con una pata, tres veces, y revisa qué salió."""
    a = B0(cadera=(.06, -.03, .02), torso=(12, 0, 0), giro=(6, 0, 4), cabeza=(16, 0, 0), cola=(18, 8, 0), pieD=pie(.045, 0, .06, 0, 20)); f = con(a, pieI=pie(-.02, .16, .26, 0, -12, -18, -10)); g = con(a, pieI=pie(-.03, 0, -.10, 6, -12)); h = con(a, pieI=pie(-.04, .15, -.46, 0, -12, 52, 20), torso=(17, 0, 0), cadera=(.06, -.05, .05), cola=(28, 12, 0)); m_ = B0(cabeza=(44, -10, 0), torso=(26, -4, 0), giro=(8, 0, 0), cadera=(0, -.05, 0), mirada=(0, -8), cola=(26, 8, 0), cejaD=.12, parpadoD=.12, parpadoI=.2)
    K = [(0, P0()), (.45, a)]
    for i in range(3): s = .62 + .42*i; K += [(s, f), (s + .12, g), (s + .24, h)]
    return claves(K + [(1.95, a), (2.30, m_), (2.75, con(m_, cabeza=(46, 12, 6))), (3.15, con(m_, cabeza=(40, 0, -6), parpadoD=.5, parpadoI=.5)), (T_ESB, P0())])
def fx_escarbar(t, W, pos):
    d = {}
    for i in range(3):
        s = .75 + .42*i; d.update(polvo(t, s, V(-.24, .05, -.22), 4, 1.0, .5, base=4*i, abre=.5))
        for k in range(3): u = (t - s)/.45; j = (i*3 + k) % 9; d.update({f'Trozo{j}': (V(-.24 + .08*(k - 1), .06 + 2.2*u - 4.4*u*u, -.2 - 1.6*u - .2*k), rx(9*u + k) @ rz(5*u), .16)} if 0 < u < .5 else {})
    return junta(d, brillo(t, 2.95, V(.04, .06, .80), 0, .7, .4))

T_REC = 5.0
def _recluta():
    """El huevo se destapa otra vez. Él lo tapa con un dedo. Se vuelve a destapar. Lo vuelve a tapar, y le deja el dedo encima."""
    D = lambda y, cu=.75: mano((-.470, 1.150 + y, .300), (.55, .20, .70), (.30, -.90, .10), cu, 'R', polo=(1, -.1, -.4), pulgar=.6); a = B0(cabeza=(34, -30, 0), torso=(8, -10, 0), mirada=(-2, -7), cenoD=2, cenoI=2, cejaD=.08, cejaI=.08, parpadoD=.34, parpadoI=.34); L_ = dict(lanL=parada(a, -.74, 1.355, .32)); b = con(a, **L_, manoI=D(.13)); c_ = con(a, **L_, manoI=D(.035)); k = con(b, cabeza=(20, -10, 0), torso=(3, -4, 0), cenoD=10, cenoI=10); s = con(c_, cabeza=(32, -30, 8), parpadoD=.62, parpadoI=.62, cejaD=.02, cejaI=.02)
    def suma(p, t): p['tapa'][0] = curva([(0, 0), (.30, 0), (.42, .9), (1.40, .95), (1.50, 0), (1.80, 0), (1.92, .85), (2.60, 1.0), (2.72, 0), (3.10, 0), (3.20, .12), (3.32, 0), (3.50, .10), (3.62, 0), (5, 0)], t); p['ojosH'][:] = (-20 + 12*math.sin(5*t), 8 + 6*math.sin(3*t))
    return claves([(0, P0()), (.80, a), (1.15, b), (1.32, con(b, manoI=D(.15))), (1.48, c_), (1.66, b), (1.90, k), (2.15, a if False else con(b, cabeza=(34, -30, 0))), (2.45, con(b, manoI=D(.15), cejaD=.16, cejaI=.16)), (2.68, c_), (3.60, s), (4.05, s), (4.40, con(a, manoI=lanza((-.64, 1.355, .26), (-.02, 1, .03), (.25, -.10, 1)))), (T_REC, P0())], suma=suma)
def fx_recluta(t, W, pos): return junta(brillo(t, 1.47, pos['TapaH'] + V(0, .10, .08), 0, .45, .25), brillo(t, 2.68, pos['TapaH'] + V(0, .10, .08), 1, .45, .25))

T_SIE = 7.2
def _siesta():
    """Duerme parado en una pata, como corresponde, colgado de la lanza. Hasta que se le resbala."""
    a = B0(cadera=(-.08, -.02, 0), giro=(0, 4, -4), torso=(6, 0, 4), cabeza=(14, -4, 6), parpadoD=.72, parpadoI=.78, cenoD=-4, cenoI=-4, pieD=pie(-.10, .34, .06, 0, 14, 40, 30, 0), pieI=pie(.030, 0, -.02, 0, -10)); b = con(a, cabeza=(36, -8, 14), torso=(13, 0, 7), cadera=(-.10, -.045, 0), parpadoD=1, parpadoI=1, boca=6); r = con(b, cabeza=(44, -10, 20), torso=(20, 0, 14), giro=(0, 4, -11), cadera=(-.14, -.08, .04), manoI=lanza((-.76, 1.30, .28), (.20, 1, .02), (.25, -.10, 1)))
    s = B0(cabeza=(-10, 0, 0), torso=(-7, 0, 0), cadera=(0, .05, 0), parpadoD=-.05, parpadoI=-.05, ojo=1.08, cejaD=.28, cejaI=.28, cenoD=0, cenoI=0, golilla=.9, boca=34, alaD=(.35, .3, -1, -.2, .5), alaI=(.35, .3, -1, -.2, .5), pieD=pie(.07, 0, .16, 0, 24), pieI=pie(-.06, 0, -.08, 0, -22), cresta=(1.1, 0), cola=(20, 26, 0)); y = B0(cabeza=(-6, 0, 0), torso=(-6, 0, 0), cenoD=20, cenoI=20, parpadoD=.40, parpadoI=.40)
    def suma(p, t): k = tramo(t, 1.6, 4.75, .5, .1); q = math.sin(TAU*(t - 1.6)/1.45); mas(p, torso=(-2.2*q*k, 0, 0), respira=1.3*q*k, cabeza=(-2.4*q*k, 0, 0), boca=6*max(0, q)*k, barba=5*q*k, tapa=.7*tramo(t, 2.6, 4.6, .3, .1))
    return claves([(0, P0()), (.90, a), (1.70, b), (3.40, b), (4.55, r), (4.80, con(r, cabeza=(50, -10, 24), giro=(0, 4, -15))), (4.92, s), (5.35, s), (5.55, con(s, cabeza=(-8, -44, 0), ojo=1.03)), (5.80, con(s, cabeza=(-8, 42, 0), ojo=1.03, boca=10)), (6.20, y), (T_SIE, P0())], suma=suma)
def fx_siesta(t, W, pos):
    d = {}
    for i in range(3):
        for k in range(2):
            u = (t - 1.9 - .48*i - 1.45*k)/1.35
            if 0 < u < 1: d[f'Zeta{i}'] = (pos['Cabeza'] + V(-.35 - .30*u + .06*math.sin(6*u), .55 + .85*u, .20), rz(.35*math.sin(5*u)), nace(u, .2, .4)*(1.0 + 1.1*u))
    return junta(d, admira(t, 4.88, W, pos, .7), plumas(t, 4.92, V(0, 1.7, .1), 6, 1.3, 9, .9))

T_EJE = 5.0
def _ejercicio():
    """La kata de la lanza: la hace girar en la palma, estoca a un lado, barre, y la clava: «¡Au!»."""
    a = B0(manoI=lanza((-.62, 1.55, .50), (.1, 1, .1), (.2, .1, 1)), cadera=(0, -.05, 0), torso=(0, -10, 0), cabeza=(-2, 6, 0), cenoD=18, cenoI=18, pieD=pie(.06, 0, .24, 0, 14), pieI=pie(-.06, 0, -.16, 0, -30)); g1 = con(a, arma=360, torso=(0, 6, 0)); e1 = con(a, arma=360, manoI=lanza((-.10, 1.62, 1.02), (.06, .04, 1), (.10, .1, .8), polo=(.9, -.5, -.6)), torso=(14, 24, 0), giro=(8, 18, 0), cadera=(0, -.16, .16), cabeza=(-14, -26, 0), pieD=pie(.06, 0, .46, 0, 8), boca=24, golilla=.6, alaI=(.5, .3, -1, -.3, .5))
    b2 = con(a, arma=360, manoI=lanza((-.92, 1.75, -.20), (-.55, .75, -.40), (-.7, .3, -.4), polo=(1, -.3, -.6)), torso=(-4, -34, 0), giro=(0, -14, 0), cabeza=(-4, 40, 0)); s2 = con(a, arma=360, manoI=lanza((.02, 1.36, .82), (.92, -.10, .42), (.40, -.1, .9), polo=(1, -.2, -.1)), torso=(10, 40, 0), giro=(4, 14, 0), cabeza=(-4, -36, 0), cadera=(0, -.10, .08), alaI=(.7, .5, -1, -.4, .5)); u_ = con(a, arma=360, manoI=lanza((-.60, 2.02, .30), (-.02, 1, .04), (.2, .3, 1)), torso=(-9, 0, 0), cadera=(0, .04, 0), cabeza=(-12, 0, 0)); d_ = con(a, arma=360, manoI=lanza((-.62, 1.345, .34), (-.02, 1, .03), (.25, -.10, 1)), torso=(6, 0, 0), cadera=(0, -.07, .02), cabeza=(-6, 0, 0), boca=34, golilla=.8, alaD=(.3, .3, -1, -.3, .5), alaI=(.3, .3, -1, -.3, .5)); y = con(a, arma=360, manoI=lanza((-.64, 1.355, .26), (-.02, 1, .03), (.25, -.10, 1)), torso=(-4, 0, 0), cadera=(0, 0, 0), cabeza=(-4, 0, 0))
    def suma(p, t): p['rueda'][0] = 0
    return claves([(0, P0()), (.45, a), (.95, g1), (1.15, con(g1, manoI=lanza((-.70, 1.62, .04), (.1, .10, 1), (.10, .1, .8), polo=(.9, -.3, -.8)), torso=(0, -20, 0))), (1.32, e1), (1.60, e1), (2.05, b2), (2.35, s2), (2.62, con(s2, torso=(8, 44, 0))), (3.05, u_), (3.22, u_), (3.34, d_), (3.75, d_), (4.15, y), (T_EJE, con(P0(), arma=360))], atraso=dict(arma=0))
def fx_ejercicio(t, W, pos): x = V(-.62, .02, .34); return junta(ESTELAS['EstelaK'](t) if 'EstelaK' in ESTELAS else {}, punzada(t, 1.30, en_l(W, pos, 1.2), (.06, .04, 1), .9), polvo(t, 3.34, x + V(0, .05, 0), 6, 1.4, .55, abre=.6), aro_(t, 3.34, x, 1.0, .45, .1), grito(t, (3.36, 3.48), W, pos, .8, .45), brillo(t, .72, en_l(W, pos, 1.4), 0, .8, .3))
ESTELAS = {}


# ------------------------------------------------------------------------------ armarlo todo
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    import gallo_espartano_pelea as K; II, GG = ('I', 'I'), ('G', 'G')
    def T_(f, T):                                                  # el reloj de las llamas
        def g(t): e.tic = t; return f(t)
        return g
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, 'I'), ('Guardia_loop', T_GUA, p_guardia, None, 30, 'G'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 60, '-'), ('Avanzar_loop', T_AVA, p_avanzar, None, 30, '-'),
         ('Revista', T_REV, _revista(), fx_revista, 30, II), ('Lustrar', T_LUS, _lustrar(), fx_lustrar, 30, II), ('Dibujo', T_DIB, _dibujo(), fx_dibujo, 30, II), ('Maiz', T_MAI, _maiz(), fx_maiz, 30, II), ('Escarbar', T_ESB, _escarbar(), fx_escarbar, 30, II), ('Recluta', T_REC, _recluta(), fx_recluta, 30, II), ('Siesta', T_SIE, _siesta(), fx_siesta, 30, II), ('Ejercicio', T_EJE, _ejercicio(), fx_ejercicio, 60, II),
         ('Alerta', K.T_ALE, K._alerta(), K.fx_alerta, 60, ('I', 'G')), ('Descansar', K.T_DES, K._descansar(), K.fx_descansar, 30, ('G', 'I')), ('Estocada', K.T_EST, K._estocada(), K.fx_estocada, 60, GG), ('Barrido', K.T_BAR, K._barrido(), K.fx_barrido, 60, GG), ('Escudazo', K.T_ESC, K._escudazo(), K.fx_escudazo, 60, GG), ('Doble', K.T_DOB, K._doble(), K.fx_doble, 60, GG),
         ('Patada', K.T_PAT, K._patada(), K.fx_patada, 60, GG), ('Espolonazo', K.T_ESP, K._espolonazo(), K.fx_espolonazo, 60, GG), ('Falange', K.T_FAL, K._falange(), K.fx_falange, 60, GG), ('Lluvia', K.T_LLU, K._lluvia(), K.fx_lluvia, 60, GG), ('Jabalina', K.T_JAB, K._jabalina(), K.fx_jabalina, 60, GG), ('Escudo_volador', K.T_VOL, K._escudo_volador(), K.fx_volador, 60, GG), ('Testudo', K.T_TES, K._testudo(), K.fx_testudo, 60, GG), ('Canto', K.T_CAN, K._canto(), K.fx_canto, 30, GG), ('Furia', K.T_FUR, K._furia(), K.fx_furia, 60, GG),
         ('Impacto', K.T_IMP, K._impacto(), K.fx_impacto, 60, GG), ('Impacto_fuerte', K.T_FUE, K._fuerte(), K.fx_fuerte, 60, GG), ('Aturdido_loop', K.T_ATU, K.p_aturdido, K.fx_aturdido, 30, '-'), ('Victoria', K.T_VIC, K._victoria(), K.fx_victoria, 30, II), ('Muerte', K.T_MUE, K._muerte(), K.fx_muerte, 60, ('G', '-')), ('Derrotado_loop', K.T_DER, K.p_derrotado, None, 30, '-'), ('Aparecer', K.T_APA, K._aparecer(), K.fx_aparecer, 60, ('-', 'I'))]
    return [(n, T, T_(f, T), fx, fps, u) for n, T, f, fx, fps, u in L]

class Tieso:
    """Para las estelas basta el esqueleto, sin tela ni plumas."""
    def __init__(s, e): s.e = e
    def reinicia(s): pass
    def paso(s, p, dt): return s.e.resolver(p)
def estelas(m, e):
    """Las medialunas de los golpes salen del recorrido real de la punta."""
    import gallo_espartano_pelea as K; pu = lambda u0, u1: (lambda W, pos: (en_l(W, pos, u0), en_l(W, pos, u1))); ine = Tieso(e); es = lambda W, pos: (pos['Espada'] + W['Espada'] @ (R_esp(.50)), pos['Espada'] + W['Espada'] @ (R_esp(.12))); d_, n_, s_, B = E_['R'].EJES['Espada']
    def R_esp(z): return -d_*z
    ES_ = lambda l: (lambda W, pos: (pos['Pie' + l] + W['Garra' + l] @ V(0, -.06, .42), pos['Pie' + l] + W['Garra' + l] @ V(0, .02, .02)))
    ESTELAS['EstelaB'] = estela(m, e, ine, 'EstelaB', K._barrido(), K.G_BAR - .10, .78, pu(1.48, .55), 18, .60, dura=.16)
    ESTELAS['EstelaK'] = estela(m, e, ine, 'EstelaK', _ejercicio(), 2.12, 2.40, pu(1.48, .60), 14, .55, dura=.16)
    ESTELAS['EstelaE'] = estela(m, e, ine, 'EstelaE', K._jabalina(), K.G_JAB[1] - .12, 2.00, es, 12, .95, dura=.15)
    j = K._espolonazo()
    for nom, g, l in (('EstelaS', K.G_ESP[0], 'D'), ('EstelaT', K.G_ESP[1], 'I'), ('EstelaU', K.G_ESP[2], 'D')): ESTELAS[nom] = estela(m, e, ine, nom, j, g - .11, g + .02, ES_(l), 12, .95, dura=.17)

_G = {}
def _hornea(nombres):
    """Hornea un grupo de clips en otro proceso; devuelve [(nombre, duración, cuadros, fps)]."""
    m, R = _G['m'], _G['R']; e = esqueleto(m, R); E_['e'] = e; ine = inercia(m, e, R); base = _G['base']; out = []; T_ = {q[0]: q for q in clips(e, R)}
    for n in nombres:
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); q = hornear(m, e, ine, n, T, f, fps, fx, _G['escala'], sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if n == 'Muerte' and 'Derrotado_loop' in _G['faltan']: _, T2, f2, fx2, fps2, _ = T_['Derrotado_loop']; m.clips.clear(); q = hornear(m, e, ine, 'Derrotado_loop', T2, f2, fps2, fx2, _G['escala'], sigue=True, calienta=T2*2); out.append(('Derrotado_loop', T2, q, fps2))
    return out
def animar(m, R, escala, solo=None, guarda=None):
    """solo: hornea nada más que esos clips (y los dos reposos, de donde salen todos). guarda: archivo donde dejar los reposos ya horneados, para probar más rápido."""
    e = esqueleto(m, R); E_.update(e=e, R=R, m=m)
    if solo is None or {'Barrido', 'Ejercicio', 'Jabalina', 'Espolonazo'} & set(solo): estelas(m, e); e = esqueleto(m, R); E_['e'] = e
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
    """Una postura quieta con la tela y las plumas ya asentadas. viento: cuánto sopla, para que la capa quede volando."""
    ine.reinicia(); q = con() if p is None else p
    for i in range(int(dura*120)):
        e.tic = i/120
        if viento: q['viento'][0] = viento*suave(i/120/dura*1.4)
        o, W, pos = ine.paso(q, 1/120)
    for v in o.values():
        if 't' in v: v['t'] = np.asarray(v['t'], float)*E_['R'].ESCALA
    m.clip(nombre, .1, lambda t, o=o: o, 30); return o, W, pos
def preparar(m, R): e = esqueleto(m, R); E_.update(e=e, R=R, m=m); ine = inercia(m, e, R); return e, ine
