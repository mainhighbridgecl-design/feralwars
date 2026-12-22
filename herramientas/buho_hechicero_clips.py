"""Animaciones del Búho Hechicero (108), el primer élite. El esqueleto y lo que se mueve solo (plumas, túnica, llamas, libros) están en
buho_hechicero_huesos.py.

Es un mago viejo, sabio y cascarrabias: lento y solemne cuando nadie lo molesta, enorme cuando abre las alas. Los gestos salen y vuelven a
Idle; los hechizos, a Guardia_loop, que es como espera en combate.
"""
import math, multiprocessing, os, random
import numpy as np
from prismas import *
from bipedo import *
from buho_hechicero_huesos import *
import bipedo
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido, brillo

# ------------------------------------------------------------------------------ postura base
MANO_I = mano((-.505, .880, .330), (.10, .52, .85), (.72, -.52, .46), .30, polo=(1.0, .02, -.60))                 # la mano libre, recogida sobre la faja
BASE = dict(cadera=(0, 0, 0), giro=(0, -4, 0), torso=(4, 0, 0), cabeza=(2, 0, 0), parpadoD=.20, parpadoI=.24, cenoD=4, cenoI=4, cejaD=0, cejaI=0, pieD=pie(.020, 0, .050, 0, 16), pieI=pie(-.020, 0, -.030, 0, -20), manoD=mano((.60, 1.05, .34), (0, 1, 0), (0, 0, 1)), manoI=MANO_I, **PROPIO)
con, mas, claves = posturas(BASE, AT)
E_ = {}

def baston(Q, a, d, u=None, w='R', polo=(.85, -.55, -.45), cierra=1.0):
    """La mano del bastón puesta para que el punto u del bastón (el plumín, si no se dice) quede en Q, con el bastón apuntando hacia a."""
    e = E_['e']; a = uni(np.array(a, float)); RM = M_(a, np.cross(np.array(d, float), a)) @ e.ma['D']['M'].T; g = e.agarre + e.ma['D']['a']*(e.R.NIB if u is None else u); return mano(np.array(Q, float) - RM @ g, a, d, cierra, w, polo)
def pinza(Q, a, d, w='C', cierra=.5, polo=(1, -.4, 0), largo=.21, pulgar=None):
    """La mano libre puesta para que las yemas queden en Q."""
    e = E_['e']; a = uni(np.array(a, float)); RM = M_(a, np.cross(np.array(d, float), a)) @ e.ma['I']['M'].T; return mano(np.array(Q, float) - RM @ (e.ma['I']['d']*largo + e.ma['I']['n']*.05), a, d, cierra, w, polo, pulgar)
def B0(**k): return con(manoD=baston((.700, .010, .420), (-.05, 1, -.05), (-.30, -.10, .95)), **k)

T_IDLE = 6.0
def p_idle(t):
    """Apoyado en su pluma, lee de reojo el atlas; respira hondo, mira a los lados sin apuro y parpadea lento."""
    T = T_IDLE; b = aire(t, 2.0); s1 = seno(t, T); par = max(campana(t, 1.55, .16), campana(t, 3.62, .14), campana(t, 3.90, .13), campana(t, 5.45, .16)); p = B0()
    cab = curva([(0, -18), (1.30, -20), (1.75, 6), (3.10, 8), (3.55, 26), (4.55, 27), (5.10, -16), (6, -18)], t); mir = curva([(0, -7), (.5, -4), (.9, -9), (1.35, -5), (1.60, 8), (3.05, 2), (3.35, 10), (4.6, 4), (4.95, -10), (6, -7)], t); cae = curva([(0, 8), (1.30, 9), (1.75, 0), (3.10, 1), (3.55, -2), (4.55, -1), (5.10, 8), (6, 8)], t)
    mas(p, cadera=(.010*s1, .010*b - .004, 0), giro=(0, 1.2*s1, 1.0*s1), torso=(-1.8*b + .8, cab*.12, -1.0*s1), cabeza=(cae - .8*b, cab, 2.2*s1 + 4*campana(t, 4.05, .8)), respira=1.1*b - .25, mirada=(mir, -5 + 4*ps(t, 1.4, 1.8) - 4*ps(t, 4.9, 5.3)), parpadoD=.80*par, parpadoI=.78*par, cejaD=.10*campana(t, 3.6, .7), cejaI=.16*campana(t, 3.7, .7),
        manoD=(0, 0, 0, .012*s1, 0, 0, *[0]*11), manoI=(.006*s1, .012*b, 0, *[0]*14), sombrero=(.012*campana(t, 3.65, .6), 0, 0), perla=(0, 360*t/T), ojolib=(.8*math.sin(TAU*t/T), .3*math.cos(TAU*2*t/T), 1.0*max(campana(t, 2.4, .14), campana(t, 5.0, .14))))
    p['libB'][8] = curva([(0, 0), (.30, .001), (1.05, 1.0), (1.06, 0), (6, 0)], t); return p

T_GUA = 2.0
def GU(**k): return con(cadera=(0, -.035, .02), giro=(4, -16, 0), torso=(8, -8, 0), cabeza=(-2, 14, 0), parpadoD=.10, parpadoI=.10, cenoD=15, cenoI=15, cejaD=-.02, cejaI=-.02, pieD=pie(.045, 0, .150, 0, 14), pieI=pie(-.060, 0, -.130, 0, -30), manoD=baston((.62, .94, .66), (.30, .84, .40), (-.20, -.50, .85), u=0), manoI=mano((-.62, 1.14, .52), (.10, .92, -.36), (-.24, .40, .88), .16, 'R', polo=(1, -.55, -.35)),
                         alaD=(.34, .30, -1, -.45, .7), alaI=(.52, .30, -1, -.30, .6), libA=(-1.10, 1.95, .10, -60, 10, 22, .42, .35, 0, 0), libB=(-1.42, 1.02, .22, 18, 0, -6, .86, .10, 0, 0), libC=(.98, 2.25, -.10, 30, 0, 0, .55, 1.0, 0, 0), ojolib=(0, 0, 0), nina=.80, **k)
def p_guardia(t):
    """En combate: medio agachado, alas a medio abrir, los libros girando a su alrededor y la perla encendida."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(.012*w, -.016*b, .008*w), giro=(0, 1.5*w, 0), torso=(1.6*b, 0, 1.2*w), cabeza=(-1.6*b, -1.0*w, 1.5*w), respira=.8*b, manoD=(.010*w, .016*b, .012*w, .03*w, 0, .03*b, *[0]*11), manoI=(-.012*b, .030*b, .020*w, *[0]*14), alaD=(.05*b, 0, 0, 0, 0), alaI=(.07*b, 0, 0, 0, 0), perla=(.10*b, 360*t/T), parpadoD=.7*campana(t, 1.3, .10), parpadoI=.7*campana(t, 1.3, .10), ojolib=(.5*w, 0, 0)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ ayudas de los efectos
def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
def en_b(W, pos, u, v=0.0): e = E_['e']; return pos['Baston'] + W['Baston'] @ (e.ma['D']['a']*u + Z_*v)              # un punto del bastón: u = NIB es el plumín; .30, la perla
def nib(W, pos): return en_b(W, pos, E_['e'].R.NIB)
def perla(W, pos): return en_b(W, pos, .30, .05)
def mecha(pos, i): return pos[f'Llama{i}'].copy()
def nace(u, a=.18, b=.30): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))         # crece, se queda y se va
def soplo(t, i, t0, pos):
    """La vela i se apaga en t0: un hilito de humo que sube."""
    u = (t - t0)/.95; d = {}
    if 0 < u < 1: c = mecha(pos, i); d[f'Humito{i}'] = (c + V(.05*math.sin(5*u + i), .05 + .42*u, .04*math.cos(4*u + i)), ry(3*u + i), nace(u, .12, .6)*(.45 + .9*u))
    return d
def estrellas(t, t0, dura, sale, llega, n=12, base=0, sube=.25, gira=1.2, e=1.0, escalon=.05, sem=2):
    """Estrellas de la noche que viajan de sale(i) a llega(i), en espiral y titilando."""
    az = random.Random(sem); d = {}
    for i in range(n):
        a, r, dl = az.uniform(0, TAU), az.uniform(.10, .30), az.uniform(-.02, .02); u = (t - t0 - escalon*i - dl)/dura
        if 0 < u < 1: p, q = np.asarray(sale(i), float), np.asarray(llega(i), float); k = suave(u); w = a + gira*TAU*u; d[f'Estre{base + i}'] = (mz(p, q, k) + V(math.cos(w)*r, sube*math.sin(math.pi*u) + .10*math.sin(w*1.3), math.sin(w)*r)*math.sin(math.pi*u), rz(3*u + a) @ rx(.6*math.sin(w)), e*nace(u, .2, .25)*(.75 + .35*math.sin(17*t + a)))
    return d
def salpica(t, t0, c, v, n=10, base=0, dura=.55, abre=1.6, sem=5, e=1.0):
    """Gotas de tinta que saltan y caen."""
    az = random.Random(sem); d = {}; u = t - t0
    if 0 < u < dura:
        for i in range(n):
            w = np.asarray(v, float) + V(az.uniform(-1, 1), az.uniform(-.2, 1.1), az.uniform(-1, 1))*abre; x = np.asarray(c, float) + w*u - V(0, bipedo.G_*.62*u*u, 0); vv = w - V(0, bipedo.G_*1.24*u, 0)
            if x[1] > .02: d[f'Gota{base + i}'] = (x, lleva(Y1, uni(vv)), e*nace(u/dura, .1, .35)*az.uniform(.7, 1.2))
    return d
def plumones(t, t0, c, n=6, dura=1.6, sem=4, v=1.0):
    """Plumitas que se sueltan y bajan meciéndose."""
    az = random.Random(sem); d = {}
    for i in range(n):
        a, r, dl = az.uniform(0, TAU), az.uniform(.5, 1.1)*v, az.uniform(0, .10); u = (t - t0 - dl)/dura
        if 0 < u < 1: q = 1 - (1 - min(1, u*3))**2; d[f'Plumon{i}'] = (np.asarray(c, float) + V(math.cos(a)*r*q + .10*math.sin(9*u + a), .35*q - 1.0*u*u + .05*math.sin(12*u), math.sin(a)*r*q), ry(a + 2*math.sin(5*u)) @ rx(.7*math.sin(8*u + a)) @ rz(3*u), nace(u, .06, .2)*az.uniform(.8, 1.2))
    return d
def aro_(t, t0, c, r1, dura=.5, r0=.15, nom='Onda', alto=1.0): u = (t - t0)/dura; return {nom: (np.asarray(c, float), I3, V((mz(r0, r1, 1 - (1 - u)**2.2)), alto*(1 - u)**1.2 + .02, (mz(r0, r1, 1 - (1 - u)**2.2))))} if 0 < u < 1 else {}
def murcielagos(t, L, dura=.9, e=1.0):
    """L: [(segundo en que sale, de dónde, a dónde)]: cada uno aletea, da una vuelta y se tira en picada."""
    P = E_['e'].P; d = {}
    for i, (t0, p, q) in enumerate(L):
        u = (t - t0)/dura
        if not 0 < u < 1: continue
        p, q = np.asarray(p, float), np.asarray(q, float); s = 1 if i % 2 else -1; cam = lambda u: mz(p, q, u**1.35) + V(s*(.62 - .10*i)*math.sin(math.pi*u)*math.cos(2.2*u), (.62 + .07*i)*math.sin(math.pi*u**.8), 0) + V(math.sin(9*u + i), math.cos(8*u + i), 0)*.05; x = cam(u); dr = uni(cam(min(1, u + .02)) - cam(max(0, u - .02))); R_ = M_(np.cross(Y1, dr), uni(Y1 - dr*dr[1])) @ rz(-s*.7*math.cos(math.pi*u)); k = e*nace(u, .16, .10)*1.25; n = f'Murci{i}'; d[n] = (x, R_, k); f = .25 + .85*math.sin(TAU*(t - t0)*8.5 + i)
        for l, sg in (('D', 1), ('I', -1)): d[n + l] = (x + R_ @ (P[n + l] - P[n])*k, R_ @ rz(sg*f), k)
    return d
def luna_en(x, giro_, e, i=0, parada=0.0, halo=1.0, va=None, cola=1.0):
    """Una luna que vuela girando como sierra, ladeada para que se le vea la curva desde cualquier lado; parada: 1 = de frente, como en el cielo.
    va: hacia dónde vuela; con eso arrastra su cola de cometa."""
    f = Z_ if va is None else uni(va); s_ = 1 if i % 2 else -1; N = uni(Y1*.60 + np.cross(Y1, f)*.80*s_ - f*.05); S = uni(f - N*np.dot(f, N)); F = np.cross(N, S); c, q = math.cos(giro_), math.sin(giro_); R_ = mezcla_giro(np.column_stack([S*c + F*q, F*c - S*q, N]), rz(giro_), parada)
    d = {f'Luna{i}': (x, R_, e), f'Halo{i}': (x, R_ @ rz(-.35), e*halo)}
    if va is not None and cola > .02: d[f'Cola{i}'] = (np.asarray(x, float) - f*.06*e, M_(np.cross(N, f), N), V(e*(.4 + .6*cola), e*(.4 + .6*cola), e*cola))
    return d


# ------------------------------------------------------------------------------ gestos
def abiertas(x=1.10, alto=1.52, z=.04, abre=1.0, cola=(.10, -1, .06), sig=.55, d=(1, .22, .10)):
    """Las dos alas de par en par: la noche entera."""
    q = mano((x, alto, z), (0, .95, -.30), d, .06, 'R', polo=(1, -.5, -.7)); return dict(manoD=q, manoI=espejo(q), alaD=(abre, *cola, sig), alaI=(abre, *cola, sig))
def libre(x, y, z, a=(0, 1, 0), k=1.0): return (k, x, y, z, *a)

T_VIG = 6.2
def p_vigilar(t):
    """Los búhos no mueven los ojos: giran la cabeza. Mira atrás por un lado, atrás por el otro, y el cuerpo ni se entera."""
    T = T_VIG; b = aire(t, T/3); g = curva([(0, 0), (.55, 0), (.86, -78), (1.30, -80), (1.62, -158), (2.60, -160), (2.95, -84), (3.10, 0), (3.30, 96), (3.52, 150), (4.55, 152), (4.95, 40), (5.25, 0), (6.2, 0)], t); par = max(campana(t, c, .13) for c in (.70, 1.46, 3.05, 4.75, 5.7)); p = B0(cenoD=8, cenoI=8, parpadoD=.16, parpadoI=.16, libB=(-.95, 1.10, .55, 120, -10, 6, .30, .1, 0, 0))
    mas(p, torso=(-1.6*b, g*.03, 0), giro=(0, g*.015, 0), cabeza=(-3, 0, 0), vuelta=g, respira=b - .2, parpadoD=.8*par, parpadoI=.8*par, cejaD=.12*campana(t, 2.1, .5), cejaI=.12*campana(t, 4.0, .5), manoI=(0, .010*b, 0, *[0]*14), nina=-.18*tramo(t, 1.7, 2.7) - .18*tramo(t, 3.6, 4.6), perla=(0, 360*t/T))
    p['libC'] = np.array(LC, float) + V10(1, .35*campana(t, 2.1, .6)); return p
def V10(i, v): q = np.zeros(10); q[i] = v; return q

T_LEE = 5.0
def _leer():
    a = B0(cabeza=(17, -4, 0), torso=(7, -3, 0), giro=(0, -2, 0), manoI=mano((-.330, .930, .560), (-.72, .20, .55), (.62, .10, .78), .06, 'R', polo=(1, -.4, -.5)), libB=(-.12, 1.150, .92, 176, -34, 0, .96, 0, 0, 0), parpadoD=.30, parpadoI=.30, cenoD=2, cenoI=2, mirada=(0, -9), nina=1.12)
    b = con(a, cabeza=(10, -4, -5), cejaD=.16, cejaI=.20, parpadoD=.02, parpadoI=.02, ojo=1.05, nina=.75, torso=(2, -3, 0)); c = con(a, cabeza=(22, 0, 3), torso=(10, -3, 0), parpadoD=.40, parpadoI=.40, cenoD=7, cenoI=7, libB=(-.12, 1.10, .84, 176, -38, 0, .96, 0, 0, 0)); d = con(a, cabeza=(4, 0, 0), parpadoD=.95, parpadoI=.95, libB=(-.16, 1.16, .90, 170, -20, 0, .02, 0, 0, 0)); K = [(0, P0()), (.65, a), (2.15, a), (2.42, b), (2.85, b), (3.15, c), (4.05, c), (4.25, d), (4.42, con(d, cabeza=(-2, 0, 0), parpadoD=.10, parpadoI=.10, libB=(-.30, 1.18, .95, 160, -20, 0, .02, 0, 0, 0))), (T_LEE, P0())]
    def suma(p, t):
        e_ = tramo(t, .70, 2.20) + tramo(t, 3.20, 4.0); x = ((t*1.25) % 1.0)*2 - 1; mas(p, mirada=(8*x*e_, 0), cabeza=(0, 3.0*x*e_, 0)); p['libB'][8] = curva([(0, 0), (1.45, 0), (1.46, .001), (2.10, 1.0), (2.11, 0), (3.30, 0), (3.31, .001), (3.80, 1.0), (3.81, 0), (5, 0)], t); p['perla'][1] = 360*t/T_LEE*1; p['boca'] = p['boca'] + 5*tramo(t, 3.2, 4.0)*(.5 + .5*math.sin(TAU*4.2*t))
    return claves(K, suma=suma)
def fx_leer(t, W, pos):
    c = pos['LibroB'] + W['LibroB'] @ V(0, 0, .10); return junta({k.replace('Humo', 'Polvo'): v for k, v in humo(t, 4.22, c, 5, .45, .55, sube=.15, abre=.9, nom='Humo').items()}, brillo(t, 2.36, pos['OjoD'] + W['Cabeza'] @ V(.06, .10, .22), 0, .8, .4))

T_DOR = 6.4
def _dormitar():
    a = B0(cabeza=(12, -6, 4), torso=(8, -2, 2), parpadoD=.66, parpadoI=.72, cenoD=-4, cenoI=-4, nina=1.2); b = B0(cabeza=(25, -8, 8), torso=(12, -2, 3), cadera=(.02, -.035, 0), parpadoD=1, parpadoI=1, cenoD=-6, cenoI=-6, sombrero=(-.01, 13, -4), libB=(-.72, .84, .80, 146, -20, 10, .60, 0, 0, 0)); c = con(b, cabeza=(27, -8, 9))
    s = B0(cabeza=(-9, 4, 0), torso=(-4, 0, 0), cadera=(0, .045, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.30, cejaI=.30, ojo=1.12, nina=.42, respira=2.2, sombrero=(.12, -6, 3), boca=16, alaI=(.25, .4, -1, -.2, .5), libC=(1.15, 2.55, .05, 150, 10, 25, .9, 1, 0, 0)); d = B0(cabeza=(4, 0, 0), parpadoD=.42, parpadoI=.42, cenoD=9, cenoI=9)
    return claves([(0, P0()), (.7, a), (1.05, con(a, cabeza=(20, -6, 5), parpadoD=.9, parpadoI=.9)), (1.25, con(a, cabeza=(9, -6, 3), parpadoD=.45, parpadoI=.5)), (2.0, b), (3.0, c), (3.95, b), (4.08, s), (4.45, con(s, cabeza=(-5, 46, 0))), (4.72, con(s, cabeza=(-5, -50, 0), ojo=1.06)), (5.15, d), (5.75, con(d, parpadoD=.30, parpadoI=.30)), (T_DOR, P0())], suma=_dorm_suma)
def _dorm_suma(p, t):
    k = tramo(t, 1.9, 3.95, .3, .05); r = math.sin(TAU*(t - 1.9)/1.02); mas(p, torso=(-2.2*r*k, 0, 0), respira=.9*r*k, cabeza=(-1.6*r*k, 0, 0), perla=(-.45*k, 360*t/T_DOR)); q = tramo(t, 2.7, 4.02, .5, .06)
    p['libC'] = p['libC']*(1 - q) + np.array((.30 + .05*math.sin(9*t), 1.96 - .16*campana(t, 3.55, .14) - .16*campana(t, 3.98, .12), .86, 186, 24, 0, .55, 1.0, 0, 0))*q; p['velas'] = p['velas']*(1 - .35*k)
def fx_dormitar(t, W, pos):
    n = pos['Pico'] + W['Cabeza'] @ V(.030, -.055, .150); d = {}; k = (t - 2.0)/1.96
    if 0 < k < 1: d['Burbuja'] = (n, W['Cabeza'] @ rz(-1.15), (.25 + .75*(.5 + .5*math.sin(TAU*(t - 1.9)/1.02 - 1.2)))*suave(min(1, k*4))*1.25)
    for i, t0 in enumerate((2.25, 2.80, 3.35)):
        u = (t - t0)/1.15
        if 0 < u < 1: d[f'Zeta{i}'] = (pos['Cabeza'] + V(-.62 - .26*u + .06*math.sin(6*u), .42 + .80*u, .36), rz(.35*math.sin(5*u)), nace(u, .2, .4)*(1.3 + 1.0*u))
    return junta(d, estallido(t, 3.97, n + V(0, .08, .05), .42, .18), plumones(t, 4.05, pos['Pecho'] + V(0, .1, .3), 5, 1.4, 8, .7))

T_ESC, T_TRAZO = 5.0, (.95, 2.95)
def _punto_runa(k):
    """Dónde va el plumín cuando lleva escrita una fracción k de la runa."""
    L = E_['e'].R.RUNA; n = len(L); i = min(n - 1, int(k*n)); f = k*n - i; return mz(L[i][0], L[i][1], f)
C_RUNA = V(-.10, 1.72, 1.32)
def _escribir():
    pl = lambda q: baston(C_RUNA + q, (.34, -.42, -.80), (-.40, -.30, .80), polo=(1, -.5, -.3)); a = con(manoD=pl(_punto_runa(0)), manoI=mano((-.46, .900, .36), (.1, .5, .85), (.72, -.4, .5), .3, polo=(1, .02, -.6)), torso=(5, -8, 0), giro=(2, -8, 0), cabeza=(-2, -4, 0), parpadoD=.22, parpadoI=.22, cenoD=3, cenoI=3, mirada=(0, 2), cara_b=(-.6, .2, 1), libB=(-1.05, 1.20, .55, 120, -10, 0, .75, 0, 0, 0))
    f0, f1 = T_TRAZO; m_ = con(a, cabeza=(-6, 2, -7), torso=(-3, -4, 0), manoD=pl(V(.42, -.18, -.20)), parpadoD=.36, parpadoI=.36, cejaD=.12, cejaI=.12); k_ = con(a, manoD=pl(V(.10, .02, .06)), cabeza=(4, -2, 0), torso=(9, -8, 0)); K = [(0, P0()), (f0 - .15, a), (f0, a), (f1, con(a, manoD=pl(_punto_runa(1)))), (3.25, m_), (3.62, m_), (3.76, k_), (4.0, con(m_, mirada=(12, 9), cabeza=(-8, 14, 0))), (4.4, con(P0(), mirada=(10, 12), cabeza=(-6, 16, 0))), (T_ESC, P0())]
    def suma(p, t):
        k = min(1, max(0, (t - f0)/(f1 - f0)))
        if f0 < t < f1 + .02: p['manoD'] = np.array(pl(_punto_runa(k)), float); q = _punto_runa(k); mas(p, cabeza=(-q[1]*22, q[0]*20, 0), mirada=(q[0]*14, q[1]*14))
        p['perla'] = np.array([1 + .25*tramo(t, f0, 3.8), 360*t/T_ESC])
    return claves(K, suma=suma)
def fx_escribir(t, W, pos):
    d = {}; L = E_['e'].R.RUNA; f0, f1 = T_TRAZO; n = len(L); se = suave((t - 3.76)/.20)
    for i in range(n):
        ti = f0 + (f1 - f0)*(i + .25)/n
        if t > ti and se < 1: p = L[i][0]*(1 - se); lat = 1 + .10*math.sin(9*t + i); d[f'Trazo{i}'] = (C_RUNA + p + V(0, .012*math.sin(3*t + i*.4), .02*se), rz(se*3), suave((t - ti)/.10)*(1 - se)*lat)
    if f0 < t < f1: d.update(brillo(f0 + .09 + (t*1.0 % .12), f0, nib(W, pos), 0, .45, .5))
    sale = C_RUNA + V(0, 0, .05); return junta(d, estallido(t, 3.86, sale, .55, .22, nom='ChoqueV'), murcielagos(t, [(3.88, sale, V(.95, 2.75, .10))], 1.05, 1.1), estrellas(t, 3.86, .8, lambda i: sale, lambda i: sale + V(math.cos(i*1.05)*.7, math.sin(i*1.05)*.6, .1), 6, 0, .1))

T_VEL = 4.2
def _vela():
    lb = (-1.22, 1.02, .12, 128, -8, 0, .38, .10, 0, 0); a = B0(cabeza=(-15, 16, 7), mirada=(11, 15), cejaD=.22, cejaI=.10, parpadoD=.02, parpadoI=.10, cenoD=-4, cenoI=6, libB=lb); b = con(a, manoI=mano((-.40, 1.300, .560), (-.35, .30, -.85), (.30, .92, .20), .30, 'R', polo=(1, -.5, -.2)), alaI=(.10, .3, -1, -.3, .5), cabeza=(-13, 14, 6), parpadoD=.40, parpadoI=.40, cenoD=6, cenoI=6)
    c = con(b, manoI=mano((-.36, 1.330, .600), (-.35, .30, -.85), (.42, .84, .34), 1.0, 'R', polo=(1, -.5, -.2), pulgar=1)); s = con(b, cabeza=(-4, 6, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.30, cejaI=.30, ojo=1.08, nina=.45, sombrero=(.05, -5, 0), mirada=(9, 13)); d = B0(cabeza=(4, -2, 0), parpadoD=.98, parpadoI=.98, cenoD=-6, cenoI=-6, respira=.9)
    K = [(0, P0()), (.45, P0()), (.95, a), (1.45, a), (1.80, b), (2.02, b), (2.10, c), (2.20, s), (2.55, s), (3.05, d), (3.55, d), (T_VEL, P0())]
    def suma(p, t): p['velas'][0] = curva([(0, 1), (.30, 1), (.36, .3), (.44, .8), (.52, 0), (2.09, 0), (2.18, 2.5), (2.40, 2.1), (2.75, 1), (4.2, 1)], t); p['perla'][1] = 360*t/T_VEL
    return claves(K, suma=suma)
def fx_vela(t, W, pos): dd = pos['DedosI'] + W['ManoI'] @ V(-.09, 0, .02); return junta(soplo(t, 0, .50, pos), brillo(t, 2.09, dd, 0, .9, .25), estallido(t, 2.12, mecha(pos, 0) + V(0, .08, 0), .5, .2))

T_ACI = 4.0
def _acicalar():
    a = B0(manoI=mano((-.80, 1.230, .420), (.20, .95, .10), (-.72, .10, .68), .05, 'R', polo=(1, -.6, -.4)), alaI=(.62, .25, -1, .12, .3), cabeza=(17, -48, -10), torso=(6, -12, -3), giro=(0, -8, 0), parpadoD=.55, parpadoI=.62, cenoD=-3, cenoI=-3, libB=(-1.30, 1.55, .95, 130, -10, 0, .30, .1, 0, 0), libA=(-1.35, 2.05, -.40, -72, 0, 5, .05, 0, 0, 0)); b = con(a, cabeza=(27, -40, -14), torso=(10, -10, -3)); c = con(a, cabeza=(20, -58, -8)); m_ = B0(manoI=mano((-.60, 1.05, .52), (.10, .85, .50), (-.10, -.20, .97), .1, 'R', polo=(1, -.4, -.5)), alaI=(.25, .25, -1, -.1, .5), cabeza=(13, -30, 0), parpadoD=.05, parpadoI=.05, cejaD=.14, cejaI=.14, nina=.8)
    K = [(0, P0()), (.60, a), (1.05, b), (1.50, c), (1.95, b), (2.12, con(b, cabeza=(18, -44, -16))), (2.45, m_), (3.05, con(m_, cabeza=(24, -22, 0), mirada=(0, -8))), (3.45, con(m_, cabeza=(20, -16, 0), parpadoD=.5, parpadoI=.5)), (T_ACI, P0())]
    def suma(p, t): k = tramo(t, .55, 2.10); mas(p, boca=k*(6 + 6*math.sin(TAU*6.5*t)), cabeza=(k*1.8*math.sin(TAU*6.5*t), 0, k*1.5*math.sin(TAU*3.2*t))); p['perla'][1] = 360*t/T_ACI
    return claves(K, suma=suma)
def fx_acicalar(t, W, pos):
    u = (t - 2.12)/1.85
    if not 0 < u < 1: return {}
    c = V(-.42, 1.42, .82); return {'Plumon0': (c + V(.16*math.sin(7*u), -1.36*u**1.15, .10*math.cos(5*u)), ry(1.4*math.sin(5*u)) @ rx(.5*math.sin(7*u + 1)) @ rz(.8*math.cos(7*u)), nace(u, .05, .08)*1.5)}


# ------------------------------------------------------------------------------ andar, correr y volar
T_CAM, A_CAM, B_CAM = 1.20, .200, .62
def p_caminar(t):
    """Camina como quien piensa: balanceándose, con el bastón marcando el paso y los libros detrás."""
    u = t/T_CAM; reb = math.cos(2*TAU*u - .5); g = math.sin(TAU*(u + .05)); g2 = math.cos(TAU*u); p = con(); p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_CAM, .085, B_CAM, 24, 0, sg*-.03, sg*14, 12)) for f, sg in ((0, 1), (.5, -1)))
    q = (u + .30) % 1.0; zb = curva([(0, .74), (.55, .20), (.62, .18), (.80, .52), (1, .74)], q); yb = .01 + .16*math.sin(math.pi*max(0, (q - .55)/.45))**1.2                                                                                                # el bastón: apoya, queda atrás y vuelve por el aire
    mas(p, cadera=(-.036*g, .004 - .020*reb, 0), giro=(1, 8*g2, -5.5*g), torso=(5 + 1.4*reb, -12*g2, 5.0*g), cabeza=(2 - 1.4*math.cos(2*TAU*u - 1.3), 4*g2, 2.4*g), respira=.3*reb, parpadoD=.6*campana(t, .7, .10), parpadoI=.6*campana(t, .7, .10), viento=.9, perla=(0, 360*u))
    p['manoD'] = np.array(baston((.715, yb, zb), (-.05, 1, -.10 + .35*(zb - .46)), (-.30, -.10, .95))); mas(p, manoI=(0, .014*reb, .020*g2, *[0]*14)); p['libA'] = np.array((-1.0, 1.66, -.75, -40, 0, 8, .05, 0, 0, 0)); p['libB'] = np.array((-.55, 1.42, -1.05, 20, 0, 0, .04, .15, 0, 0)); p['libC'] = np.array((.72, 2.02, -.62, -30, 8, 0, .6, 1.1, 0, 0)); return p

T_COR, A_COR, B_COR = .54, .240, .42
def p_correr(t):
    """Se arremanga la túnica y corre con sus patas larguísimas, medias a rayas y todo."""
    u = t/T_COR; reb = math.cos(2*TAU*(u - .06)); g = math.sin(TAU*(u + .10)); g2 = math.cos(TAU*(u + .02)); p = con(cabeza=(-5, 0, 0), parpadoD=.02, parpadoI=.02, cejaD=.20, cejaI=.20, nina=.62, boca=12, ojo=1.04)
    p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_COR, .300, B_COR, 40, 6, sg*-.04, sg*6, 26)) for f, sg in ((0, 1), (.5, -1)))
    mas(p, cadera=(-.020*g, .235 - .040*reb, .02), giro=(8, 12*g2, -5*g), torso=(13 + 3*reb, -17*g2, 6*g), cabeza=(-2.4*math.cos(2*TAU*u - 1.6), 0, 2.5*g), respira=.3*reb, viento=3.6, boca=4*reb, perla=(0, 360*u))
    p['manoD'] = np.array(baston((.50, 1.28 + .03*reb, .30 + .03*g2), (.30, .72, -.62), (-.10, .10, .98), u=0, polo=(1, -.4, -.3))); p['manoI'] = np.array(mano((-.40, .985 + .03*reb, .46 - .03*g2), (-.2, .75, .6), (.60, -.60, .45), 1.0, 'R', polo=(1, -.2, -.5))); p['alaI'] = np.array((.10, .4, -1, -.6, .5)); p['alaD'] = np.array((.10, .4, -1, -.6, .5)); p['sombrero'] = np.array((.018 + .018*reb, -4, 0))
    p['libA'] = np.array((-.95, 1.75, -1.10, -20, 0, 10, .35, .9, 0, 0)); p['libB'] = np.array((-.32, 2.78, -1.00, 14, 0, 0, .40, .9, 0, 0)); p['libC'] = np.array((.80, 1.80, -1.35, -20, 10, 0, .7, 1.4, 0, 0)); return p

T_VUE = 1.30
def VO(z, y=1.16, x=1.10, ab=1.0, **k):
    """Postura de vuelo: el cuerpo echado, la noche hacia abajo y la pluma gigante agarrada con las patas, como cola."""
    q = mano((x, y, z), (0, .95, -.30), (1, .10, .35*z), .05, 'R', polo=(1, -.25, -.9)); return con(raiz=(0, .62, 0), raiz_g=(58, 0, 0), manoD=q, manoI=espejo(q), alaD=(ab, .08, -1, -.10*z, .5), alaI=(ab, .08, -1, -.10*z, .5), cabeza=(-50, 0, 0), torso=(-4, 0, 0), pieD=pie(-.105, -.06, .435, 0, 0, 30, 30, 1), pieI=pie(.105, -.06, .435, 0, 0, 30, 30, 1), libre=libre(0, .42, .60, (.0, -1, .10)), cara_b=(0, 0, 1), viento=0.0, parpadoD=.12, parpadoI=.12, cenoD=12, cenoI=12, nina=.7,
                 libA=(-.95, .10, -.55, -30, -50, 0, .30, 1.0, 0, 0), libB=(.95, -.05, -.60, 30, -50, 0, .30, 1.0, 0, 0), libC=(.35, -.75, -.75, 0, -50, 0, .7, 1.3, 0, 0), **k)
def p_volar(t):
    """Vuelo de búho: aletazos lentos y anchos, en silencio, con la cabeza quieta como si colgara de un hilo."""
    a = TAU*t/T_VUE; s = math.sin(a); c = math.cos(a); z = .02 - .50*c + .06*math.cos(2*a); p = VO(z, 1.17 - .05*abs(c), 1.12 - .10*max(0, -s)); mas(p, raiz=(0, -.085*math.cos(a - .55), 0), raiz_g=(3.5*math.sin(a - .4), 0, 0), cabeza=(-3.5*math.sin(a - .4), 0, 0), respira=.4*s, perla=(0, 360*t/T_VUE), viento=1.6); mas(p, manoD=(0, 0, 0, 0, 0, .35*s, 0, 0, .40*s, *[0]*8), manoI=(0, 0, 0, 0, 0, .35*s, 0, 0, .40*s, *[0]*8)); return p
def fx_volar(t, W, pos):
    """La noche se le va cayendo de las alas."""
    d = {}
    for i in range(12):
        u = (t/T_VUE + i*.381) % 1.0; l = 'D' if i % 2 else 'I'; n = f'Pri{l}{(i*5) % 9}b'; x = pos[n] + W[n] @ V(0, 0, 0); d[f'Estre{i}'] = (V((1 if i % 2 else -1)*(1.25 + .45*((i*7) % 5)/4), 1.45 - .55*u, .25 - 1.75*u - .3*((i*3) % 4)/3), rz(4*u + i), .62*nace(u, .25, .45))
    return d


# ------------------------------------------------------------------------------ combate
def con_baston(x=1.04, y=1.50, z=.20, a=(0, 1, 0), d=(1, 0, .30)): return baston((x, y, z), a, d, u=0, polo=(1, -.5, -.7))
def gala(**k):
    """El despliegue: alas arriba y adelante, bastón en alto. Es lo que hacen los búhos de verdad para dar miedo."""
    q = abiertas(1.06, 1.60, .16); q['manoD'] = con_baston(1.06, 1.56, .28); return {**q, **k}

T_SOR = 2.0
def _sorpresa():
    s = B0(cabeza=(-8, 0, 0), torso=(-6, 0, 0), cadera=(0, .03, -.02), parpadoD=-.05, parpadoI=-.05, cejaD=.32, cejaI=.32, ojo=1.13, nina=.36, sombrero=(.13, -8, 2), respira=2.0, boca=12, libA=(-1.10, 1.85, -.35, -60, 0, 8, .35, .6, 0, 0), libB=(-.85, 1.35, .80, 146, -10, 0, .3, .4, 0, 0), libC=(.98, 2.50, -.10, 150, 0, 0, .95, 1, 0, 0), ojolib=(0, 0, -.1))
    j = GU(); j = con(j, cadera=(0, -.150, .02), torso=(22, 0, 0), giro=(8, 0, 0), cabeza=(6, 0, 0), manoD=baston((.36, 1.02, .66), (.12, 1, -.10), (-.5, -.1, .85), u=0), manoI=mano((-.30, 1.05, .62), (.2, .8, .5), (.75, -.1, .6), .3, 'R', polo=(1, -.3, -.4)), alaD=(.10, .2, -1, -.2, .5), alaI=(.10, .2, -1, -.2, .5), parpadoD=.35, parpadoI=.35, cenoD=20, cenoI=20, nina=.5)
    g = con(GU(), **gala(), cadera=(0, .060, .04), torso=(-3, 0, 0), giro=(3, 0, 0), cabeza=(3, 0, 0), parpadoD=.02, parpadoI=.02, cenoD=19, cenoI=19, nina=.55, ojo=1.10, boca=26, respira=2.6, sombrero=(.03, -3, 0), perla=(1.6, 0), pieD=pie(.080, 0, .080, 0, 22), pieI=pie(-.080, 0, -.040, 0, -26), libA=(-1.35, 2.35, -.35, -60, 0, 14, .55, .9, 0, 0), libB=(1.35, 2.30, -.35, 40, 0, -8, .9, .5, 0, 0), libC=(0, 2.95, -.45, 180, 0, 0, .8, 1, 0, 0))
    def suma(p, t): k = tramo(t, .72, 1.42, .06, .25); mas(p, manoD=(0, .012*math.sin(TAU*15*t)*k, 0, *[0]*14), manoI=(0, .012*math.sin(TAU*15*t + 1)*k, 0, *[0]*14), cabeza=(.9*math.sin(TAU*15*t)*k, 0, 0)); p['perla'][1] = 360*t/T_SOR
    return claves([(0, P0()), (.10, s), (.30, s), (.50, j), (.58, j), (.72, g), (1.40, con(g, boca=8)), (T_SOR, G0())], suma=suma)
def fx_sorpresa(t, W, pos):
    k = nace((t - .06)/.95, .10, .2); d = {'Admira': (V(-.34, 2.72 + .05*math.sin(9*t), .34), rz(.10 + .08*math.sin(TAU*6*t)), k*1.45)} if k > 0 else {}
    return junta(d, aro_(t, .70, V(0, .03, .1), 2.5, .60, nom='Onda'), estrellas(t, .70, 1.05, lambda i: pos[f"Sec{'D' if i % 2 else 'I'}{(i*3) % 8}b"], lambda i: V((1 if i % 2 else -1)*(1.5 + .2*(i % 4)), 1.4 + .25*(i % 5), 1.3), 12, 0, .35, .7, 1.2, .015), plumones(t, .70, V(0, 1.35, .25), 6, 1.25, 2, 1.6))

T_PLU, G_PLU = 1.25, .42
def pun(grip, n, d, **k): return baston(grip, tuple(-q for q in n), d, u=0, **k)                                     # el plumín por delante, como lanza
def _plumazo():
    a = con(GU(), manoD=pun((.74, 1.46, .06), (.42, .84, .10), (.10, -.30, .95), polo=(1, -.3, -.6)), torso=(-4, 30, 0), giro=(0, 6, 0), cadera=(.02, .010, -.05), cabeza=(-2, 6, 4), alaD=(.55, .3, -1, -.3, .4), manoI=mano((-.52, 1.16, .60), (.1, .9, .3), (.3, .2, .9), .1, 'R', polo=(1, -.5, -.3)), cenoD=20, cenoI=20)
    h = con(GU(), manoD=pun((.34, 1.24, .74), (-.10, .16, 1), (-.55, -.65, .10), polo=(1, -.3, -.3)), torso=(14, -6, 0), giro=(5, -14, 0), cadera=(0, -.06, .12), cabeza=(2, 10, 0), alaD=(.75, .5, -1, -.8, .4), pieD=pie(.045, 0, .330, 0, 8), nina=.6, boca=14)
    f = con(h, manoD=pun((-.10, 1.02, .66), (-.90, -.36, .26), (-.20, -.50, -.80), polo=(1, -.2, -.2)), torso=(17, -36, 0), giro=(6, -24, 0), cabeza=(2, 28, 0), manoI=mano((-.92, 1.26, -.05), (.1, .9, .3), (-.8, .1, .3), .1, 'R', polo=(1, -.5, -.3)), alaI=(.75, .3, -1, -.2, .5), boca=6)
    return claves([(0, G0()), (.22, a), (.32, con(a, torso=(-6, 34, 0))), (G_PLU, h), (.52, f), (.68, con(f, torso=(15, -34, 0))), (T_PLU, G0())], suma=lambda p, t: p.__setitem__('perla', np.array([1 + .8*campana(t, .42, .3), 360*t/T_PLU])))
def fx_plumazo(t, W, pos): return junta(ESTELAS['EstelaA'](t), estallido(t, G_PLU + .005, V(.05, 1.22, 1.72), .80, .22, .2, nom='ChoqueV'), salpica(t, .40, nib(W, pos) if t < .43 else V(.02, 1.2, 1.7), (-1.6, .8, 1.0), 10, 0, .60, 1.3, 6))

T_ALE, G_ALE = 1.30, .46
def _aletazo():
    a = con(GU(), manoI=mano((-.98, 1.52, -.34), (0, .95, .2), (-.8, .3, -.4), .05, 'R', polo=(1, -.5, -.9)), alaI=(.90, .15, -1, -.25, .5), torso=(-3, -34, 0), giro=(0, -12, 0), cabeza=(-2, 34, 0), cadera=(-.02, .015, -.04), cenoD=20, cenoI=20)
    h = con(GU(), manoI=mano((-.52, 1.34, .92), (0, .95, -.1), (.1, .15, 1), .05, 'R', polo=(1, -.4, -.2)), alaI=(1, .75, -.85, .10, .5), torso=(13, 16, 0), giro=(5, 4, 0), cabeza=(0, -10, 0), cadera=(0, -.05, .10), pieI=pie(-.040, 0, .220, 0, -14), pieD=pie(.045, 0, -.06, 0, 24), nina=.6, boca=16)
    f = con(h, manoI=mano((.02, 1.20, .92), (.1, .9, .1), (.85, .05, .5), .05, 'R', polo=(1, -.2, -.1)), alaI=(.85, .95, -.6, -.1, .5), torso=(12, 38, 0), giro=(5, 14, 0), cabeza=(0, -30, 0), boca=5); return claves([(0, G0()), (.24, a), (.34, con(a, torso=(-4, -37, 0))), (G_ALE, h), (.58, f), (.76, f), (T_ALE, G0())])
def fx_aletazo(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):                                            # plumas como cuchillos que salen con el viento
        u = (t - .42 - .012*i)/.55; a = math.radians(-34 + 14*i); dr = uni(V(math.sin(a), .04*(i % 3 - 1), math.cos(a)))
        if 0 < u < 1: d[f'Plumon{i}'] = (V(-.15 + .1*i, 1.22 + .07*((i*5) % 3), 1.0) + dr*3.4*(1 - (1 - u)**1.6), M_(np.cross(Y1, dr), Y1) @ rz(5*u + i), 1.9*nace(u, .06, .4))
    return junta(d, estrellas(t, .42, .60, lambda i: V(-.4 + .08*i, 1.1 + .06*(i % 5), .95), lambda i: V(-1.6 + .29*i, 1.0 + .12*(i % 4), 3.5), 12, 0, .1, .5, 1.0, .010), aro_(t, .44, V(-.05, 1.15, 1.35), 1.0, .30, .2) if False else {}, estallido(t, G_ALE + .01, V(-.12, 1.25, 1.75), .62, .20, .3))

T_LUN, G_LUN = 1.45, .54
def _luna():
    a = con(GU(), manoD=baston((.52, 1.66, .22), (-.10, 1, .12), (-.2, .3, .95), u=0, polo=(1, -.2, -.5)), torso=(-10, 12, 0), giro=(-2, 0, 0), cabeza=(-14, 4, 0), cadera=(0, .050, -.05), alaD=(.70, .3, -1, -.2, .5), manoI=mano((-.72, 1.46, .42), (.1, .9, -.2), (-.3, .7, .5), .06, 'R', polo=(1, -.5, -.4)), alaI=(.75, .3, -1, -.1, .5), parpadoD=.02, parpadoI=.02, nina=.6, mirada=(2, 10), perla=(1.7, 0))
    h = con(GU(), manoD=baston((.34, 1.26, .86), (-.16, .32, 1), (-.3, -.9, .2), u=0, polo=(1, -.4, -.2)), torso=(20, -14, 0), giro=(7, -10, 0), cabeza=(-4, 14, 0), cadera=(0, -.080, .14), pieD=pie(.045, 0, .320, 0, 8), manoI=mano((-.94, 1.22, -.22), (.1, .9, .2), (-.8, .1, -.3), .06, 'R', polo=(1, -.5, -.6)), alaI=(.9, .2, -1, -.35, .5), alaD=(.6, .5, -1, -.8, .4), boca=18, nina=.55, perla=(.5, 0)); return claves([(0, G0()), (.26, a), (.44, con(a, torso=(-13, 14, 0))), (G_LUN, h), (.72, con(h, perla=(.8, 0))), (T_LUN, G0())], suma=lambda p, t: p['perla'].__setitem__(1, 720*t/T_LUN))
def fx_luna(t, W, pos):
    d = {}; x0 = V(.10, 2.78, .10); f = suave((t - .14)/.26)
    if .14 < t < G_LUN: d.update(luna_en(mz(perla(W, pos), x0, suave(min(1, (t - .14)/.2))) if t < .44 else mz(x0, V(.10, 1.75, 1.05), suave((t - .44)/.10)), 6*t, 1.5*f, 0, 1 - suave((t - .40)/.14)))
    u = (t - G_LUN)/.62
    if 0 <= u < 1: x = V(.10*(1 - u), 1.75 - .60*suave(u*1.6), 1.05 + 5.0*u); d.update(luna_en(x, 26*(t - G_LUN), 1.5*(1 - max(0, (u - .82)/.18)), 0, va=V(-.02, -.10, 1), cola=min(1, u*5)*(1 - suave((u - .75)/.25)))); d.update({f'Estre{i}': (x - V(.18*math.sin(i*2.1), .16*math.cos(i*3.3), .22 + .24*i), rz(i + 6*t), .8*nace(min(.99, u + .05), .1, .3)*(1 - i/11)) for i in range(9)})
    return junta(d, estallido(t, G_LUN - .02, V(.10, 1.72, 1.1), .55, .2), brillo(t, .36, x0, 0, 1.4, .3))

T_TRE, G_TRE = 2.20, (.86, 1.16, 1.46)
def _tres():
    a = con(GU(), **gala(), torso=(-5, 0, 0), cadera=(0, .05, -.02), cabeza=(-9, 0, 0), parpadoD=.02, parpadoI=.02, nina=.55, perla=(1.6, 0), mirada=(0, 8)); K = [(0, G0()), (.42, a), (.70, a)]
    for i, g in enumerate(G_TRE): s = (0, 1, -1)[i]; h = con(a, torso=(14, -20*s, 0), cabeza=(2, 14*s, 0), cadera=(0, -.03, .08), manoI=mano((-.62, 1.32, .80), (0, .9, -.3), (.05, .1, 1), .05, 'R', polo=(1, -.4, -.3)) if s <= 0 else a['manoI'], manoD=con_baston(.70, 1.42, .74, (-.1, .75, .7)) if s >= 0 else a['manoD'], boca=14, mirada=(0, 0)); K += [(g, h), (g + .13, mezcla(h, a, .35))]
    return claves(K + [(T_TRE, G0())], suma=lambda p, t: p['perla'].__setitem__(1, 720*t/T_TRE))
def fx_tres(t, W, pos):
    d = {}
    for i, g in enumerate(G_TRE):
        ap_ = .18 + .13*i; a = TAU*(i/3 + .55*t); c = V(math.cos(a)*1.0, 2.95 + .10*math.sin(3*t + i), .10 + math.sin(a)*.55); u = (t - g)/.60
        if ap_ < t < g: k = suave((t - g + .14)/.14); d.update(luna_en(mz(c, V((0, .62, -.62)[i], 1.85, .95), k), 4*t + i, suave((t - ap_)/.18)*1.05, i, 1 - k, .8))
        elif 0 <= u < 1: w = lambda u: mz(V((0, .62, -.62)[i], 1.85, .95), V((0, -.18, .18)[i], .95, 5.6), u) + V((0, .8, -.8)[i]*math.sin(math.pi*u), .15*math.sin(math.pi*u), 0); d.update(luna_en(w(u), 28*(t - g), 1.15*(1 - max(0, (u - .82)/.18)), i, va=w(u + .02) - w(u - .02), cola=min(1, u*5)*(1 - suave((u - .75)/.25))))
        d.update({k_: v for k_, v in brillo(t, ap_ + .10, c, i, 1.0, .28).items()})
    return d

T_MUR, G_MUR = 1.90, .66
def _murci():
    a = con(GU(), manoD=pun((.66, 1.02, .30), (.55, -.62, .35), (.10, -.10, .99), polo=(1, -.4, -.5)), torso=(12, 26, 4), giro=(4, 4, 0), cabeza=(4, -4, 4), cadera=(.03, -.10, -.04), alaD=(.35, .4, -1, -.4, .4), cenoD=18, cenoI=18, nina=.6)
    h = con(GU(), manoD=pun((.10, 1.58, .66), (-.34, .74, .58), (-.75, .05, -.55), polo=(1, -.3, -.2)), torso=(-6, -20, -4), giro=(0, -12, 0), cabeza=(-6, 18, -4), cadera=(-.02, .050, .08), alaD=(.90, .4, -1, -.5, .4), pieD=pie(.045, 0, .260, 0, 8), manoI=mano((-.86, 1.34, .10), (.1, .9, .2), (-.8, .2, .3), .05, 'R', polo=(1, -.5, -.6)), alaI=(.85, .2, -1, -.2, .5), boca=20, parpadoD=.02, parpadoI=.02); s = con(h, manoD=pun((.30, 1.42, .86), (-.05, .10, 1), (-.7, -.6, .1), polo=(1, -.3, -.2)), torso=(9, -12, 0), cabeza=(-2, 12, 0), cadera=(0, -.03, .10), boca=8)
    return claves([(0, G0()), (.28, a), (.50, con(a, torso=(14, 30, 4))), (G_MUR, h), (.86, h), (1.02, s), (1.40, s), (T_MUR, G0())], suma=lambda p, t: p.__setitem__('perla', np.array([1 + .5*campana(t, .66, .3), 360*t/T_MUR])))
def fx_murci(t, W, pos):
    n = nib(W, pos); d = {}; k = suave((t - .20)/.30)*(1 - suave((t - .58)/.10))
    if k > .01: d['Gota0'] = (n - V(0, .02, 0), I3, 2.2*k)                                                          # la gota que engorda en la punta
    Q = [V(-.80 + .40*i, 1.80 + .16*math.sin(i*2.0), 1.50 - .06*i) for i in range(5)]
    return junta(d, ESTELAS['EstelaB'](t), salpica(t, .60, V(.05, 1.75, 1.2), (-.3, 1.6, .8), 9, 1, .70, 1.8, 3), murcielagos(t, [(.70 + .06*i, q, V((i - 2)*.22, 1.0 + .08*(i % 2), 5.2)) for i, q in enumerate(Q)], 1.0, 1.5))

T_MOR, G_MOR = 1.40, (.46, .72)
def _mordisco():
    a = con(GU(), torso=(0, 16, 0), cabeza=(-4, -6, 0), cadera=(0, .01, -.03), manoI=mano((-.50, 1.28, .20), (0, .9, .2), (.1, .5, .8), .7, 'R', polo=(1, -.4, -.4)), cenoD=20, cenoI=20, libA=(-.52, 1.95, .10, 0, -22, 90, .34, 0, 0, 1), tamL=(1.25, 1, 1), ojolib=(0, 0, 0), lengua=.5)
    h = con(GU(), torso=(14, -20, 0), cabeza=(0, 14, 0), cadera=(0, -.04, .08), manoI=mano((-.32, 1.24, .96), (0, .9, -.1), (.12, -.05, 1), .22, 'R', polo=(1, -.4, -.2)), alaI=(.65, .4, -1, -.5, .5), boca=14, tamL=(1.75, 1, 1), lengua=.55, libA=(-.06, 1.20, 1.62, 0, 2, 90, .02, 0, 0, 1)); L = lambda **k: con(h, **k)
    return claves([(0, G0()), (.24, a), (.32, a), (.41, L(lengua=1.0, libA=(-.12, 1.42, 1.16, 0, -8, 90, .66, 0, 0, 1))), (G_MOR[0], h), (.56, L(libA=(-.06, 1.26, 1.50, 0, -10, 90, .12, 0, 0, 1))), (.66, L(lengua=1.0, libA=(-.02, 1.30, 1.60, 0, -12, 90, .64, 0, 0, 1))), (G_MOR[1], L(libA=(0, 1.12, 1.90, 0, 6, 90, .02, 0, 0, 1))), (.86, L(libA=(0, 1.16, 1.84, 0, 0, 96, .02, 0, 0, 1))), (T_MOR, con(G0(), tamL=(1, 1, 1)))])
def fx_mordisco(t, W, pos): c = lambda g, z: V(0, 1.18, z); return junta(estallido(t, G_MOR[0] + .01, c(0, 2.30), .70, .20, .1), estallido(t, G_MOR[1] + .01, c(1, 2.58), .95, .24, .6, nom='ChoqueV'), {k: v for k, v in hojas(t, [(G_MOR[1] + .012*i, V(.05*i - .1, 1.2, 2.4), V((i - 2)*.7, .9 + .3*(i % 2), 1.5 + .2*i)) for i in range(5)], .75).items()})
def hojas(t, L, dura=.6, e=1.0, recta=0.0):
    """Páginas sueltas: [(segundo, de dónde, a dónde o cuánto)]; recta = 1 vuelan como cuchillas."""
    d = {}
    for i, (t0, p, q) in enumerate(L):
        u = (t - t0)/dura
        if not 0 < u < 1: continue
        p, q = np.asarray(p, float), np.asarray(q, float)
        if recta: x = mz(p, q, u); dr = uni(q - p); R_ = M_(np.cross(Y1, dr), uni(Y1 - dr*dr[1])) @ rz(7*u*(1 if i % 2 else -1) + i)
        else: x = p + V(q[0]*u, q[1]*u - 1.3*u*u, (q[2] - 1.5)*u) + V(.10*math.sin(9*u + i), 0, 0); R_ = ry(4*u + i) @ rx(1.2*math.sin(7*u + i))
        d[f'Hoja{i % 7}'] = (x, R_, e*nace(u, .06, .15)*1.25)
    return d

T_PAG, G_PAG = 2.20, .56
def _paginas():
    a = con(GU(), torso=(-2, 14, 0), cabeza=(-4, -4, 0), manoI=mano((-.60, 1.40, .42), (0, .9, -.2), (.1, .5, .8), .05, 'R', polo=(1, -.5, -.4)), alaI=(.60, .3, -1, -.2, .5), libB=(-.42, 1.44, 1.05, 4, 0, 0, .30, 0, 0, 0), tamL=(1, 1.35, 1)); h = con(GU(), torso=(12, -16, 0), cabeza=(0, 12, 0), cadera=(0, -.05, .08), manoI=mano((-.36, 1.36, .84), (0, .95, -.2), (.05, .12, 1), .05, 'R', polo=(1, -.4, -.2)), alaI=(.85, .4, -1, -.4, .5), libB=(-.08, 1.40, 1.30, 0, -4, 0, 1.0, 0, 0, 0), tamL=(1, 1.5, 1), boca=14, nina=.6)
    def suma(p, t): k = tramo(t, .50, 1.62, .06, .1); p['libB'][8] = ((t - .5)*7.0) % 1.0 + .001 if .5 < t < 1.62 else 0; mas(p, libB=(.012*math.sin(TAU*13*t)*k, .012*math.sin(TAU*17*t)*k, -.05*k*abs(math.sin(TAU*3.5*t)), *[0]*7)); p['perla'][1] = 360*t/T_PAG
    return claves([(0, G0()), (.34, a), (.46, a), (G_PAG, h), (1.55, h), (T_PAG, con(G0(), tamL=(1, 1, 1)))], suma=suma)
def fx_paginas(t, W, pos):
    c = V(-.08, 1.40, 1.42); az = random.Random(3); d = {}
    for i in range(14):
        t0 = G_PAG + .075*i; q = V(az.uniform(-.75, .75), az.uniform(.75, 1.45), 5.0)
        if 0 < (t - t0)/.50 < 1: d.update({f'Hoja{i % 7}': v for v in hojas(t, [(t0, c + V(az.uniform(-.2, .2), az.uniform(-.2, .2), 0), q)], .50, 1.75, 1).values()})
    return junta(d, brillo(t, G_PAG - .02, c, 0, 1.6, .3), estrellas(t, .60, .9, lambda i: c, lambda i: V((i - 5.5)*.22, 1.2 + .1*(i % 3), 3.6), 12, 0, .1, .8, .7, .07))

T_PIC, G_PIC, Z_PIC = 2.70, 1.52, 1.05
def _picada():
    ar = dict(libre=libre(1.05, 1.55, -.55, (.10, 1, -.1)), nina=.6, cenoD=20, cenoI=20, parpadoD=.05, parpadoI=.05); su = dict(pieD=pie(0, -.10, .10, 0, 10, 30, 20, 1), pieI=pie(0, -.10, .10, 0, -10, 30, 20, 1)); up = lambda y, z=0: dict(raiz=(0, y, z))
    a = con(GU(), **{**abiertas(1.02, 1.74, -.20), **ar}, cadera=(0, -.16, 0), torso=(16, 0, 0), cabeza=(-14, 0, 0)); b = con(GU(), **{**abiertas(1.04, 1.00, .42, cola=(.10, -.8, -.5)), **ar, **su, **up(1.05, -.25)}, torso=(6, 0, 0), cabeza=(8, 0, 0)); c = con(GU(), **{**abiertas(1.00, 1.86, -.10), **ar, **su, **up(1.55, -.45)}, torso=(-8, 0, 0), cabeza=(20, 0, 0), raiz_g=(-8, 0, 0))
    g = dict(pieD=pie(.03, .10, .52, 0, 6, -46, -34, 1), pieI=pie(-.03, .10, .52, 0, -6, -46, -34, 1)); q = con(GU(), **{**abiertas(1.10, 1.62, -.16), **ar, **g, **up(1.85, -.45)}, raiz_g=(-20, 0, 0), torso=(4, 0, 0), cabeza=(30, 0, 0), boca=22, ojo=1.08)
    v = con(q, raiz=(0, .95, .45), raiz_g=(-26, 0, 0), manoD=mano((.86, 1.80, -.34), (0, .9, .3), (.6, .8, -.2), .05, 'R', polo=(1, -.3, -.9)), manoI=espejo(mano((.86, 1.80, -.34), (0, .9, .3), (.6, .8, -.2), .05, 'R', polo=(1, -.3, -.9)))); h = con(GU(), **{**abiertas(1.06, 1.46, .10), **ar}, raiz=(0, 0, Z_PIC), cadera=(0, -.24, -.05), torso=(20, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.050, 0, .24, 0, 12), pieI=pie(-.050, 0, .20, 0, -12), boca=24, sombrero=(-.02, 4, 0))
    r_ = con(GU(), **ar, raiz=(0, 0, Z_PIC), alaD=(.6, .3, -1, -.3, .5), alaI=(.6, .3, -1, -.3, .5), manoD=mano((.78, 1.18, .30), (0, .9, .2), (.6, .1, .6), .2, 'R', polo=(1, -.5, -.5))); s1 = con(r_, raiz=(0, .05, .50), pieD=pie(.045, .08, .05, 0, 14, 10), libre=(.35, *libre(1.05, 1.55, -.55)[1:]))
    return claves([(0, G0()), (.26, a), (.36, a), (.56, b), (.80, c), (1.02, q), (1.26, con(q, raiz=(0, 1.90, -.42))), (1.40, v), (G_PIC, h), (1.80, h), (2.05, r_), (2.35, s1), (T_PIC, G0())], suma=lambda p, t: p['perla'].__setitem__(1, 720*t/T_PIC), atraso=dict(cadera=0, giro=0, cabeza=.02, manoD=.01, manoI=.01))
def fx_picada(t, W, pos):
    c = V(0, .05, Z_PIC + .30); pol = lambda t0, x, r: {k: v for k, v in polvo(t, t0, x, 6, r, .55, abre=.8).items()}
    return junta(pol(.40, V(0, .05, 0), 1.0) if t < 1.2 else pol(G_PIC, c, 1.5), aro_(t, G_PIC, V(0, .03, Z_PIC + .3), 2.0, .5), estallido(t, G_PIC + .005, c + V(0, .35, .15), 1.0, .24, .2), plumones(t, 1.54, c + V(0, .5, 0), 6, 1.1, 5, 1.2), estrellas(t, .95, .75, lambda i: V((i - 5.5)*.30, 3.1 + .1*(i % 3), -.4), lambda i: V((i - 5.5)*.06, .4, Z_PIC), 12, 0, .1, .4, .9, .012), brillo(t, 1.10, pos['Cabeza'] + V(.16, .30, .40), 0, 1.3, .3))

# el eclipse: las cinco velas se apagan una por una mientras el sol se tapa; cuando se apaga la última, revienta
T_ECL, G_ECL, VELAS_T = 5.20, 3.78, (1.40, 1.80, 2.20, 2.60, 3.00); Z_ECL = 2.35; SOL = V(0, 3.55, 1.10)
def _eclipse():
    li = libre(1.02, 1.10, .86, (.04, 1, .02)); a = con(GU(), manoD=baston((.10, .02, .98), (0, 1, 0), (-.30, -.10, .95)), torso=(12, -8, 0), cabeza=(6, 0, 0), cadera=(0, -.06, .06), cenoD=14, cenoI=14)
    b = con(GU(), **{**abiertas(1.02, 1.10, .30, .85), 'libre': li}, raiz=(0, .05, -.10), torso=(10, 0, 0), cabeza=(16, 0, 0), parpadoD=.98, parpadoI=.98, cadera=(0, -.05, 0), libA=(-1.35, 2.2, -.2, -60, 0, 0, .9, .3, 0, 0), libB=(1.35, 2.2, -.2, 60, 0, 0, .9, .3, 0, 0), libC=(0, 3.0, -.6, 180, 0, 0, .9, .6, 0, 0))
    vu = dict(pieD=pie(.02, -.10, -.02, 0, 10, 40, 20, 1), pieI=pie(-.02, -.10, -.06, 0, -10, 40, 20, 1)); c = con(b, **{**abiertas(1.10, 1.66, .06), **vu}, raiz=(0, .34, -.15), torso=(-6, 0, 0), cabeza=(-12, 0, 0), parpadoD=0, parpadoI=0, nina=1.0, cenoD=10, cenoI=10, perla=(1.8, 0)); d = con(c, **abiertas(1.12, 1.74, .02), raiz=(0, .46, -.15), nina=1.63, lustre=0, torso=(-10, 0, 0), cabeza=(-16, 0, 0), boca=10)
    e = con(d, manoD=mano((.44, 1.50, .74), (0, .9, -.2), (-.3, .4, .85), .1, 'R', polo=(1, -.3, -.3)), manoI=espejo(mano((.44, 1.50, .74), (0, .9, -.2), (-.3, .4, .85), .1, 'R', polo=(1, -.3, -.3))), alaD=(.65, .4, -1, -.1, .4), alaI=(.65, .4, -1, -.1, .4), raiz=(0, .30, -.12), torso=(16, 0, 0), cabeza=(8, 0, 0), boca=0); h = con(d, **abiertas(1.13, 1.42, -.22), raiz=(0, .56, -.38), raiz_g=(-10, 0, 0), torso=(-12, 0, 0), cabeza=(0, 0, 0), boca=30, ojo=1.10, respira=2.6, perla=(2.4, 0), libA=(-1.7, 2.5, -.6, -60, 0, 30, .9, 1, 0, 0), libB=(1.7, 2.5, -.6, 60, 0, -30, .9, 1, 0, 0))
    f = con(GU(), **{**abiertas(.96, 1.20, .16, .75), 'libre': li}, raiz=(0, .02, -.10), torso=(12, 0, 0), cadera=(0, -.10, 0), cabeza=(8, 0, 0), parpadoD=.5, parpadoI=.5, nina=1.1, lustre=.6)
    K = [(0, G0()), (.34, a), (.52, a), (.86, b), (1.30, c), (3.00, d), (3.34, d), (3.62, e), (3.72, e), (G_ECL + .02, h), (4.25, con(h, boca=12, raiz=(0, .44, -.34), raiz_g=(-5, 0, 0))), (4.72, f), (T_ECL, G0())]
    def suma(p, t):
        for i, tv in enumerate(VELAS_T): p['velas'][i] = curva([(0, 1), (tv - .10, 1), (tv - .05, 1.5), (tv, .2), (tv + .04, 0), (G_ECL, 0), (G_ECL + .10, 2.4), (4.5, 1.2), (T_ECL, 1)], t)
        p['fria'][0] = curva([(0, 0), (3.5, 0), (3.7, 1), (4.70, 1), (4.95, 0), (5.2, 0)], t); p['rueda'][0] = 360*2*(suave((t - .9)/3.6)); k = tramo(t, 3.05, G_ECL, .4, .05); mas(p, raiz=(.008*math.sin(TAU*17*t)*k, .008*math.sin(TAU*13*t)*k, 0)); p['perla'][1] = 720*t/T_ECL
    return claves(K, suma=suma, atraso=dict(cadera=0, giro=0))
def fx_eclipse(t, W, pos):
    d = {}; n = sum(suave((t - tv)/.22) for tv in VELAS_T)/5; c = V(0, .025, Z_ECL); k = suave((t - .70)/.45)*(1 - suave((t - 4.35)/.45))
    if k > 0: lat = 1 + .05*math.sin(TAU*2.5*t)*n; d['Circulo'] = (c, ry(.5*t), k*1.12*lat); d['Circulo2'] = (c + V(0, .012, 0), ry(-.9*t - 1.6*n*t*.4), k*1.12*(.35 + .65*n))
    s = suave((t - 1.25)/.5)*(.42 + .58*n)*(1 - suave((t - G_ECL + .02)/.10)); tie = .012*math.sin(TAU*19*t)*n
    if s > .01: x = SOL + V(tie, .05*math.sin(2*t), 0); q = 1 + .20*suave((t - 3.3)/.4); d['SolNegro'] = (x, I3, s*1.45*q); N1 = E_['e'].R.CORONA; k_ = s*1.45*q*(.66 + .34*n); la = lambda f: 1 + .07*math.sin(f*t) + .28*suave((t - 3.35)/.40); d['Corona'] = (x, eje_giro(N1, .5*t), k_*la(13)); d['Corona2'] = (x, eje_giro(N1, -.8*t), k_*la(11))
    u = (t - G_ECL)/1.05
    if 0 < u < 1: a = 1 - (1 - min(1, u*7))**3; f = 1 - suave((u - .55)/.45); w = 1.12*a*f*(1 + .05*math.sin(40*u)); d['Columna'] = (c, ry(-2.6*u), V(w, 1.02*a*(1 - .25*suave((u - .5)/.5)), w)); w = 1.05*a*f**.7*(1 + .08*math.sin(33*u + 1)); d['Columna2'] = (c, ry(4.2*u), V(w, 1.10*a, w))
    for i, tv in enumerate(VELAS_T): d.update(soplo(t, i, tv, pos))
    d.update(aro_(t, G_ECL + .02, c + V(0, .02, 0), 3.2, .70, .8, alto=2.2)); d.update(estallido(t, G_ECL, c + V(0, .8, 0), 2.6, .34, .2, nom='ChoqueV')); d.update(estallido(t, G_ECL - .01, SOL, 1.5, .28, .5))
    al = lambda i: pos[f"Pri{'D' if i % 2 else 'I'}{(i*4) % 9}b"]; d.update(estrellas(t, 1.35 + (0 if t < 2.65 else 1.12), 1.15, al, lambda i: SOL, 12, 0, .20, .9, 1.15, .09, 7 if t < 2.65 else 8))
    if t > G_ECL: az = random.Random(5); d.update({f'Humo{i}': v for i, v in enumerate(humo(t, G_ECL + .04, c, 10, 2.1, 1.05, sube=.7, abre=.75).values())})
    return d

T_PAR, G_PAR = 1.05, .16
def _parada():
    a = con(GU(), libB=(-.02, 1.34, 1.02, 180, 4, 0, .97, 0, 0, 1), tamL=(1, 1.45, 1), torso=(-6, 0, 0), cadera=(0, -.03, -.06), cabeza=(4, 0, 0), manoI=mano((-.30, 1.22, .62), (0, .9, -.2), (.35, .1, .9), .05, 'R', polo=(1, -.4, -.3)), alaI=(.4, .4, -1, -.3, .5), parpadoD=.35, parpadoI=.35, sombrero=(.03, -3, 0)); h = con(a, libB=(-.02, 1.34, .84, 180, -4, 3, .90, 0, 0, 1), torso=(-13, 0, 0), cadera=(0, -.04, -.13), sombrero=(.05, -7, 0), parpadoD=.8, parpadoI=.8); return claves([(0, G0()), (.10, a), (G_PAR, a), (.23, h), (.55, con(a, parpadoD=.1, parpadoI=.1, cejaD=.14)), (T_PAR, con(G0(), tamL=(1, 1, 1)))])
def fx_parada(t, W, pos):
    k = suave((t - .06)/.08)*(1 - suave((t - .50)/.22)); c = V(-.02, 1.34, 1.26); d = {'Escudo': (c, rz(2.2*t), k*(1.25 + .22*campana(t, .20, .12)))} if k > .01 else {}; return junta(d, estallido(t, G_PAR, c + V(.05, .05, .12), .85, .22, .2), salpica(t, G_PAR, c, (0, 1.2, 1.6), 6, 0, .45, 1.5, 9, .6) if False else {}, brillo(t, .18, c + V(.2, .25, .1), 0, 1.2, .3))

def capullo(**k): q = mano((.20, 1.36, .56), (0, .9, .1), (-.75, .25, .55), .2, 'R', polo=(1, -.1, .1)); return dict(manoD=q, manoI=espejo(q), alaD=(.22, -.25, -1, .1, .4), alaI=(.22, -.25, -1, .1, .4), **k)
T_DES = 1.15
def _desaparecer():
    a = con(GU(), **capullo(libre=libre(0, 1.35, -.55, (.0, 1, .0), .0)), torso=(14, 0, 0), cabeza=(14, 0, 0), cadera=(0, -.10, 0), parpadoD=.9, parpadoI=.9); b = con(a, libre=libre(0, 1.45, -.35)); f = con(b, tam=.02, raiz=(0, .55, 0), tamL=(.02, .02, .02), libA=(-.2, 1.3, 0, 200, 0, 0, .1, 0, 0, 0), libB=(.2, 1.3, 0, 300, 0, 0, .1, 0, 0, 0), libC=(0, 1.5, .1, 400, 0, 0, .1, 0, 0, 0))
    return claves([(0, G0()), (.30, a), (.45, b), (.88, f), (T_DES, f)], suma=lambda p, t: mas(p, raiz_g=(0, 620*max(0, (t - .30)/.85)**1.6, 0)), atraso=dict(cadera=0, giro=0))
def remolino(t, t0, dura, signo=1): 
    """Estrellas y humo que giran alrededor y se cierran (o se abren) en el medio."""
    d = {}
    for i in range(12):
        u = (t - t0 - .012*i)/dura
        if 0 < u < 1: k = u if signo > 0 else 1 - u; r = 1.15*(1 - k)**.8 + .04; a = TAU*(i/12) + 7*k*(1 if signo > 0 else -1); d[f'Estre{i}'] = (V(math.cos(a)*r, .35 + 1.9*((i*5) % 12)/12*(1 - .4*k) + .5*k, math.sin(a)*r), rz(6*u + i), 1.25*nace(u, .15, .15))
    return d
def fx_desaparecer(t, W, pos): c = V(0, 1.25, 0); return junta(remolino(t, .25, .68), humo(t, .72, V(0, .9, 0), 10, 1.5, .55, sube=.4), estallido(t, .90, c, .95, .24, nom='ChoqueV'), plumones(t, .85, c, 6, .75, 3, 1.0) if t < T_DES else {}, aro_(t, .86, V(0, .03, 0), 1.3, .3))
T_APA = 2.10
def _aparecer():
    n = con(P0(), **capullo(libre=libre(0, 1.45, -.35)), tam=.02, raiz=(0, .75, 0), tamL=(.02, .02, .02), libA=(0, 1.4, 0, -400, 0, 0, .1, 0, 0, 0), libB=(0, 1.4, 0, -300, 0, 0, .1, 0, 0, 0), libC=(0, 1.6, .1, -400, 0, 0, .1, 0, 0, 0), parpadoD=.98, parpadoI=.98, torso=(16, 0, 0), cabeza=(18, 0, 0)); a = con(n, tam=1.0, raiz=(0, .30, 0), tamL=(.6, .6, .6)); g = con(P0(), **{**abiertas(1.10, 1.60, .10), 'libre': libre(0, 1.55, -.50)}, tamL=(1, 1, 1), raiz=(0, .02, 0), torso=(-6, 0, 0), cabeza=(-7, 0, 0), parpadoD=0, parpadoI=0, cenoD=8, cenoI=8, nina=.8, cadera=(0, .05, 0), respira=1.8, sombrero=(.05, -4, 0), boca=12, libA=(-1.3, 2.3, -.3, -60, 0, 0, .5, .8, 0, 0), libB=(1.25, 2.2, -.3, 60, 0, 0, .8, .5, 0, 0), libC=(.5, 2.8, -.3, 180, 0, 0, .8, 1, 0, 0))
    return claves([(0, n), (.30, n), (.72, a), (.92, con(a, raiz=(0, .06, 0), cadera=(0, -.12, 0))), (1.10, g), (1.45, con(g, boca=0)), (T_APA, P0())], suma=lambda p, t: (mas(p, raiz_g=(0, -540*(1 - suave((t - .30)/.62)), 0)), p['perla'].__setitem__(1, 360*t/T_APA)), atraso=dict(cadera=0, giro=0))
def fx_aparecer(t, W, pos): c = V(0, 1.3, 0); return junta(remolino(t, .02, .62, -1), humo(t, .24, V(0, .8, 0), 10, 1.4, .6, sube=.4), brillo(t, .05, c, 0, 2.2, .35), estallido(t, .28, c, .9, .22, nom='ChoqueV'), aro_(t, 1.04, V(0, .03, 0), 2.1, .5), plumones(t, 1.05, V(0, 1.4, .2), 6, 1.0, 6, 1.4))

T_FUR, G_FUR = 2.80, 1.10
def _furia():
    a = con(GU(), **capullo(), torso=(28, 0, 0), cabeza=(26, 0, 0), cadera=(0, -.16, 0), parpadoD=.95, parpadoI=.95, cenoD=22, cenoI=22, libre=libre(0, 1.45, -.50, (0, 1, .0), .0)); a2 = con(a, libre=libre(0, 1.50, -.50)); g = con(GU(), **{**abiertas(1.12, 1.68, .04), 'libre': libre(0, 1.75, -.50)}, raiz=(0, .16, 0), torso=(-14, 0, 0), cabeza=(-24, 0, 0), cadera=(0, .05, 0), parpadoD=-.05, parpadoI=-.05, cenoD=22, cenoI=22, nina=.34, ojo=1.14, boca=36, respira=3.0, sombrero=(.14, -10, 0), perla=(2.4, 0), pieD=pie(.09, -.02, .05, 20, 24), pieI=pie(-.09, -.02, -.02, 20, -24))
    def suma(p, t):
        k = tramo(t, .30, G_FUR, .5, .04) + .8*tramo(t, G_FUR, 2.05, .04, .4); mas(p, cabeza=(1.6*math.sin(TAU*14*t)*k, 1.2*math.sin(TAU*11*t)*k, 0), raiz=(.010*math.sin(TAU*16*t)*k, 0, 0)); p['velas'] = np.ones(5)*curva([(0, 1), (.4, .7), (1.0, .15), (G_FUR + .06, 3.0), (2.0, 2.2), (2.8, 1)], t); p['fria'][0] = curva([(0, 0), (.7, 0), (1.05, 1), (2.45, 1), (2.7, 0), (2.8, 0)], t); p['perla'][1] = 720*t/T_FUR; w = TAU*1.2*max(0, t - .9); q = tramo(t, .8, 2.5, .25, .4)
        for j, (n, r, y) in enumerate((('libA', 1.40, .62), ('libB', 1.40, .95), ('libC', .95, 3.05))): z = np.array((math.sin(w + j*2.1)*r, y, math.cos(w + j*2.1)*r*.9 - .1, math.degrees(w + j*2.1), 0, 20, .7, 1.2, 0, 0)); p[n] = p[n]*(1 - q) + z*q
    return claves([(0, G0()), (.34, a), (.55, a2), (1.0, con(a2, torso=(32, 0, 0), cadera=(0, -.19, 0))), (G_FUR, g), (2.0, g), (T_FUR, G0())], suma=suma, atraso=dict(cadera=0, giro=0))
def fx_furia(t, W, pos): c = V(0, 1.4, 0); return junta(aro_(t, G_FUR, V(0, .03, 0), 3.2, .7, .3, alto=2.2), aro_(t, 1.45, V(0, .03, 0), 2.8, .6, .3) if t > 1.80 and False else {}, estallido(t, G_FUR - .02, c, 2.1, .30, .2, nom='ChoqueV'), plumones(t, G_FUR, c, 6, 1.3, 9, 2.0), estrellas(t, G_FUR, 1.1, lambda i: c, lambda i: V(math.cos(i*TAU/12)*2.3, 1.2 + .3*(i % 4), math.sin(i*TAU/12)*2.3), 12, 0, .4, .5, 1.5, .0), humo(t, G_FUR + .02, V(0, .2, 0), 10, 1.9, .8, sube=.3, abre=1.0))

# ------------------------------------------------------------------------------ golpes, triunfo y muerte
T_IMP = .62
def _impacto(): h = con(GU(), torso=(-15, 14, -4), giro=(-5, 5, 0), cabeza=(-16, 10, 8), cadera=(0, -.03, -.09), parpadoD=.9, parpadoI=.75, cejaD=.12, cejaI=.12, boca=20, sombrero=(.09, -12, 6), nina=.55, manoI=mano((-.72, 1.26, .36), (.1, .9, -.2), (-.4, .5, .6), .05, 'R', polo=(1, -.5, -.5)), alaI=(.6, .3, -1, -.1, .5), libC=(1.15, 2.6, -.4, 30, 20, 30, .9, 1, 0, 0)); return claves([(0, G0()), (.07, h), (.16, h), (.34, con(GU(), torso=(12, -6, 0), cabeza=(5, 8, -3), parpadoD=.4, parpadoI=.4)), (T_IMP, G0())])
def fx_impacto(t, W, pos): c = V(.06, 1.30, .74); return junta(estallido(t, .02, c, .80, .2, .3), plumones(t, .03, c - V(0, 0, .1), 5, .6, 12, 1.1))

T_FUE = 2.60
def _fuerte():
    v = con(GU(), **{**abiertas(.92, 1.62, .34, .8), 'manoD': con_baston(.86, 1.52, .40, (-.3, 1, .2))}, raiz=(0, .26, -.40), raiz_g=(-20, 0, 0), torso=(-12, 8, 0), cabeza=(14, 0, 0), parpadoD=.98, parpadoI=.98, boca=30, sombrero=(.16, -20, 8), pieD=pie(.03, .22, .34, 0, 14, -20, 0, .6), pieI=pie(-.03, .26, .28, 0, -14, -20, 0, .6), libA=(-1.5, 2.3, -.8, -60, 20, 50, .8, 1, 0, 0), libB=(-1.3, 1.6, .7, 100, 20, -40, .8, 1, 0, 0), libC=(1.4, 2.8, -.8, 30, 20, 30, .9, 1, 0, 0))
    s = con(GU(), raiz=(0, -.345, -.42), torso=(-8, 0, 0), giro=(-10, 0, 0), cabeza=(14, 0, 0), sombrero=(-.050, 16, -7), parpadoD=1, parpadoI=1, boca=8, pieD=pie(.10, .345, .46, 0, 26, -26, -10), pieI=pie(-.10, .345, .42, 0, -26, -26, -10), manoD=baston((.80, .40, .10), (.10, 1, -.10), (.2, -.3, .9), u=NIB_SENT), manoI=mano((-.72, .72, -.05), (0, .4, .9), (-.5, -.75, .2), .1, 'R', polo=(1, .2, -.6)), alaI=(.45, .7, -1, -.2, .5), alaD=(.2, .6, -1, -.3, .5))
    l = con(s, manoI=mano((-.36, 1.62, .62), (-.6, .3, .7), (.50, .80, .10), .5, 'R', polo=(1, -.4, .1)), cabeza=(2, 0, 0)); m_ = con(l, sombrero=(.05, -12, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.24, cejaI=.24, nina=.5, manoI=mano((-.40, 1.92, .58), (-.6, .3, .7), (.40, .88, .10), .5, 'R', polo=(1, -.4, .1))); p_ = con(GU(), cadera=(0, -.20, -.04), torso=(24, 0, 0), cabeza=(-8, 0, 0), raiz=(0, 0, -.12), parpadoD=.3, parpadoI=.3, cenoD=20, cenoI=20)
    return claves([(0, G0()), (.10, con(v, raiz=(0, .12, -.16), raiz_g=(-12, 0, 0))), (.26, v), (.46, s), (.56, con(s, raiz=(0, -.31, -.42), sombrero=(-.030, 12, -5))), (.70, s), (1.05, s), (1.30, l), (1.48, m_), (1.80, m_), (2.15, p_), (T_FUE, G0())], atraso=dict(cadera=0, giro=0, cabeza=.02))
NIB_SENT = -.20
def fx_fuerte(t, W, pos): c = V(.04, 1.30, .74); return junta(estallido(t, .02, c, 1.25, .24, .3, nom='ChoqueV'), estallido(t, .025, c, .8, .2, .7), plumones(t, .04, c - V(0, 0, .2), 6, 1.5, 15, 1.7), {k: v for k, v in polvo(t, .46, V(0, .04, -.42), 6, 1.4, .55, abre=.8).items()})

T_ATU = 2.40
def p_aturdido(t):
    """Las pupilas dan vueltas cada una por su lado, el sombrero a un ojo y los libros chocando entre ellos."""
    T = T_ATU; a = TAU*t/T; p = GU(); w = math.sin(a); w2 = math.cos(a); q = con(p, manoD=baston((.72, .012, .46), (-.10 + .06*w, 1, -.12), (-.30, -.10, .95)), manoI=mano((-.62, .80, .34), (.1, .5, .8), (.2, -.9, .3), .1, 'R', polo=(1, 0, -.6)), alaD=(0, 0, -1, -.1, .5), alaI=(.10, .3, -1, -.1, .5), torso=(9, 0, 0), giro=(2, 0, 0), cabeza=(10, 0, 0), parpadoD=.34, parpadoI=.12, cenoD=-6, cenoI=8, cejaD=.02, cejaI=.18, nina=.62, boca=9, sombrero=(-.02, 8, -12), cadera=(0, -.05, 0), cara_b=(0, 0, 1))
    mas(q, cadera=(.045*w, -.012*math.cos(2*a), .03*w2), torso=(3*w2, 0, 8*w), giro=(2*w2, 0, 3*w), cabeza=(6*w2, 5*w, -13*w), mirada=(11*math.cos(2*a), 11*math.sin(2*a)), boca=3*w2, perla=(-.4, 360*t/T)); q['libA'] = np.array((-1.0 + .15*w, 1.50 + .1*w2, -.2, -72, 20*w, 30 + 20*w, .3, .4, 0, 0)); q['libB'] = np.array((-.95 - .1*w, .95, .55, 120, 10, -25*w2, .5, .4, 0, 0)); q['libC'] = np.array((.80 + .2*w2, 1.95 + .15*w, .3, 150, 30*w, 40*w2, .5, .8, 0, 0)); return q
def fx_aturdido(t, W, pos):
    d = {}; h = pos['Sombrero'] + W['Sombrero'] @ V(0, .42, 0)
    for i in range(4): a = TAU*(i/4 + t/T_ATU); d[f'Vuelta{i}'] = (h + V(math.cos(a)*.78, .06*math.sin(2*a + i), math.sin(a)*.70), ry(-a) @ rz(.4*math.sin(3*a)), 1.7)
    return d

T_VIC = 5.0
def _victoria():
    a = B0(libB=(-.10, 1.20, .98, 178, -30, 0, .95, 0, 0, 0), cabeza=(14, -3, 0), torso=(6, 0, 0), parpadoD=.3, parpadoI=.3, manoI=mano((-.34, 1.10, .78), (0, .6, .8), (.8, -.1, .5), .05, 'R', polo=(1, -.4, -.3))); b = con(a, libB=(-.12, 1.20, .96, 176, -10, 0, .02, 0, 0, 0), cabeza=(-3, 0, 0), parpadoD=.55, parpadoI=.55, cenoD=-5, cenoI=-5, torso=(-3, 0, 0)); r_ = con(b, cabeza=(-14, 0, 0), torso=(-8, 0, 0), parpadoD=.80, parpadoI=.80, boca=20, libB=(-.75, 1.30, .60, 140, 0, 0, .05, .2, 0, 0), manoI=mano((-.36, .860, .52), (-.1, .7, .7), (.90, -.1, .1), .2, 'R', polo=(1, .0, -.4)))
    g = con(P0(), **gala(), torso=(-7, 0, 0), cabeza=(-12, 0, 0), cadera=(0, .06, 0), parpadoD=.7, parpadoI=.7, boca=24, respira=1.8, perla=(1.9, 0), cenoD=-4, cenoI=-4, libA=(-1.3, 2.4, -.3, -60, 0, 0, .5, 1, 0, 0), libB=(1.3, 2.3, -.3, 60, 0, 0, .9, 1, 0, 0), libC=(0, 3.0, -.2, 180, 0, 0, .9, 1, 0, 0)); v = B0(torso=(30, 0, 0), giro=(12, 0, 0), cabeza=(22, 0, 0), cadera=(0, -.05, -.05), parpadoD=1, parpadoI=1, cenoD=-6, cenoI=-6, manoI=mano((-.26, 1.02, .66), (.1, .7, .5), (.85, .1, .5), .2, 'R', polo=(1, -.2, -.2)), alaI=(.15, .3, -1, -.3, .5), libC=(.30, 2.15, 1.0, 180, 20, 0, .7, 1, 0, 0))
    def suma(p, t): k = tramo(t, 1.15, 2.10); q = abs(math.sin(TAU*2.3*(t - 1.15))); mas(p, torso=(3.0*q*k, 0, 0), cadera=(0, .022*q*k, 0), cabeza=(-5*q*k, 0, 0), boca=9*q*k, hombroD=(6*q*k, 0), hombroI=(6*q*k, 0)); p['perla'][1] = 360*t/T_VIC
    return claves([(0, P0()), (.45, a), (.72, a), (.84, b), (1.05, b), (1.25, r_), (2.10, r_), (2.45, con(P0(), cadera=(0, -.10, 0), torso=(16, 0, 0), manoD=con_baston(.52, 1.10, .62), libre=(0, 0, 1, 1, 0, 1, 0))), (2.68, g), (3.45, g), (3.85, v), (4.35, v), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    c = V(-.12, 1.24, 1.02); return junta({k: v for k, v in polvo(t, .84, c, 5, .8, .5, abre=.8).items()}, estallido(t, .84, c, .4, .16), aro_(t, 2.66, V(0, .03, 0), 2.3, .6), estrellas(t, 2.62, 1.25, lambda i: pos[f"Sec{'D' if i % 2 else 'I'}{(i*3) % 8}b"], lambda i: V((i - 5.5)*.36, 3.25 - .05*(i - 5.5)**2 + .2*(i % 2), .1), 12, 0, .3, .8, 1.4, .02), brillo(t, 2.95, V(-.9, 2.9, .3), 0, 1.2, .4), brillo(t, 3.12, V(.8, 3.1, .3), 1, 1.0, .4), brillo(t, 3.28, V(.1, 3.35, .3), 2, 1.4, .4))

T_MUE, VELAS_M = 5.20, (.62, .92, 1.20, 1.46, 1.70); R_SUELO = dict(raiz=(0, -.545, -.55), raiz_g=(-88, 0, 0)); SUELTO = dict(mundo=1.0)
def _tendido(**k):
    """De espaldas sobre su propia noche, las alas abiertas como un manto. Libros y bastón van en medidas del piso, no del cuerpo."""
    q = mano((1.02, 1.22, -.33), (0, .95, .10), (1, .10, 0), .15, 'R', polo=(1, -.3, .3)); return con(P0(), **{**R_SUELO, **dict(mundo=1.0, tela=(.5, 26), cadera=(0, 0, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(6, -9, 5), manoD=q, manoI=espejo(q), alaD=(1, .10, -1, 0, .5), alaI=(1, .10, -1, 0, .5), pieD=pie(.05, .02, .02, 0, 24, 30, 10, 1), pieI=pie(-.05, .02, .02, 0, -30, 24, 10, 1), parpadoD=1, parpadoI=1, cenoD=-8, cenoI=-8, velas=(0, 0, 0, 0, 0), sombrero=(-.06, 10, 4), perla=(.35, 0), libre=(1, 1.16, .155, -.42, -.22, .0, -.97), cara_b=(0, 1, 0), nina=1.2,
                 libA=(-1.02, .075, .62, 28, 0, 90, .02, 0, 0, 0), libB=(.98, .045, .98, -24, -88, 0, .97, 0, 0, 0), libC=(.02, 1.02, -.36, 184, 86, 0, .74, 0, 0, 0), ojolib=(0, 0, 1)), **k})
def _muerte():
    G = lambda **k: con(GU(), **{**SUELTO, **k}); P = lambda **k: con(P0(), **{**SUELTO, **k})
    h = G(torso=(-14, 10, 0), cabeza=(-14, 6, 5), cadera=(0, -.02, -.08), parpadoD=.8, parpadoI=.8, boca=22, sombrero=(.08, -10, 4), nina=.5); c1 = P(manoD=baston((.62, .012, .56), (-.06, 1, -.08), (-.30, -.10, .95)), torso=(20, 0, 0), cabeza=(-13, 12, 6), cadera=(.02, -.14, .02), mirada=(9, 13), parpadoD=.16, parpadoI=.16, cenoD=-10, cenoI=-10, cejaD=.18, cejaI=.18, nina=1.0, manoI=mano((-.30, 1.00, .56), (.1, .7, .5), (.8, .1, .5), .3, 'R', polo=(1, -.1, -.3))); c2 = con(c1, cabeza=(-13, -14, -6), mirada=(-9, 13), cadera=(-.02, -.20, .02), torso=(24, 0, 0)); c3 = con(c1, cabeza=(18, 0, 0), mirada=(0, -8), parpadoD=.62, parpadoI=.62, cadera=(0, -.26, .02), torso=(26, 0, 0), velas=(0, 0, 0, 0, 0), libre=(0, .62, 1.0, .5, -.06, 1, -.08))
    k_ = con(_tendido(), raiz=(0, -.20, -.30), raiz_g=(-38, 0, 0), parpadoD=.8, parpadoI=.8, torso=(-6, 0, 0), cabeza=(-6, 0, 0), alaD=(.7, .3, -1, .1, .5), alaI=(.7, .3, -1, .1, .5), manoD=mano((.94, 1.44, .22), (0, .9, -.2), (.9, .4, .2), .15, 'R', polo=(1, -.3, -.3)), manoI=espejo(mano((.94, 1.44, .22), (0, .9, -.2), (.9, .4, .2), .15, 'R', polo=(1, -.3, -.3))), pieD=pie(.05, .05, .16, 0, 24, 0, 0, .7), pieI=pie(-.05, .05, .16, 0, -30, 0, 0, .7), libre=(1, .95, .95, .30, .10, .86, -.50), libA=(-1.10, 1.30, .10, -20, 20, 40, .15, .3, 0, 0), libB=(-.60, 1.05, 1.00, 60, -40, 0, .6, .3, 0, 0), libC=(.70, 2.35, .30, 184, 10, 0, .7, 1, 0, 0), boca=12)
    fi = _tendido(); L = lambda **k: con(fi, **k); ar = dict(libC=(.40, 2.05, -.30, 184, 30, 0, .7, 1, 0, 0)); K = [(0, G()), (.07, h), (.20, h), (.62, c1), (.92, c1), (1.18, c2), (1.42, c2), (1.72, c3), (1.98, c3), (2.24, k_), (2.46, L(**ar, libA=(-1.02, .42, .50, 10, 10, 75, .1, 0, 0, 0), libB=(.55, .50, 1.05, 10, -70, 10, .9, 0, 0, 0), libre=(1, 1.14, .34, -.36, -.16, .30, -.94))), (2.56, L(**ar, raiz=(0, -.49, -.55), raiz_g=(-85, 0, 0), libre=(1, 1.16, .20, -.42, -.22, .05, -.97))), (2.68, L(**ar)), (3.30, L(libC=(.20, 1.75, -.55, 184, 40, 0, .8, 1, 0, 0))), (3.80, L()), (4.10, L(respira=1.6, boca=8)), (4.75, L(respira=-.6)), (T_MUE, L())]
    def suma(p, t):
        for i, tv in enumerate(VELAS_M): p['velas'][i] = curva([(0, 1), (tv - .12, 1), (tv - .06, 1.5), (tv, .15), (tv + .04, 0), (T_MUE, 0)], t)
    return claves(K, suma=suma, atraso=dict(cadera=0, giro=0, cabeza=.02, manoD=0, manoI=0))
def suelo(p): R0 = giro(*R_SUELO['raiz_g']); c = V(0, 1.0, 0); return np.array(R_SUELO['raiz']) + c + R0 @ (np.asarray(p, float) - c)          # un punto de la postura tendida, en el mundo
def fx_muerte(t, W, pos):
    d = {}; [d.update(soplo(t, i, tv, pos)) for i, tv in enumerate(VELAS_M)]; c = V(.05, 1.30, .74); al = lambda i: suelo(V((1 if i % 2 else -1)*(.62 + .20*((i*5) % 6)), .75 - .10*((i*3) % 4), -.30))
    return junta(d, estallido(t, .02, c, 1.1, .24, .3, nom='ChoqueV'), plumones(t, .03, c, 6, 1.5, 21, 1.5) if t < 2.2 else plumones(t, 2.50, suelo(V(0, 1.0, -.2)), 6, 1.7, 22, 1.5), {k: v for k, v in polvo(t, 2.48, suelo(V(0, .95, -.4)), 6, 1.8, .7, abre=.9).items()}, estrellas(t, 2.75, 1.9, al, lambda i: al(i)*V(.75, 0, .75) + V(0, 3.4 + .25*(i % 4), 0), 12, 0, .1, .5, 1.25, .04, 9))
T_DER = 3.6
def p_derrotado(t):
    """Tendido sobre su propia noche; el librito, abierto en su pecho, sube y baja con un último suspiro que no termina nunca."""
    a = TAU*t/T_DER; b = .5 - .5*math.cos(a); p = _tendido(respira=.8*b - .3); mas(p, libC=(0, .018*b, 0, 0, 0, 0, .05*b, 0, 0, 0), cabeza=(-.8*b, 0, 0)); return p
def fx_derrotado(t, W, pos):
    d = {}
    for i in range(5): u = (t/T_DER + i*.2) % 1.0; c = mecha(pos, i); d[f'Humito{i}'] = (c + V(.05*math.sin(6*u + i), .06 + .60*u, .04*math.cos(5*u)), ry(3*u + i), nace(u, .2, .6)*(.35 + .6*u))
    for i in range(12): u = (t/T_DER + i*.381) % 1.0; x = suelo(V((1 if i % 2 else -1)*(.62 + .20*((i*5) % 6)), .75 - .10*((i*3) % 4), -.30)); d[f'Estre{i}'] = (x + V(.05*math.sin(5*u + i), .08 + 1.1*u, 0), rz(3*u + i), .60*nace(u, .3, .5))
    return d


# ------------------------------------------------------------------------------ lista, estelas y armado
ESTELAS = {}
def estelas(m, e, ine):
    al = lambda u0, u1: (lambda W, pos: (en_b(W, pos, u0), en_b(W, pos, u1))); T_ = lambda f, T: (lambda t: {**f(t), 'tic': np.array([t, T])})
    R = e.R; az = random.Random(6)
    def noche(m, i, sec):                                         # el trazo es tinta con el cielo adentro: estrellas por los dos lados
        for j in range(5):
            k = az.uniform(1.6, 6.4); a = int(k); q = mz(sec[a], sec[a + 1], k - a); w = az.uniform(.25, .85); p = mz(q[0], q[2], w); n = np.cross(q[2] - q[0], sec[a + 1][0] - sec[a][0])
            if np.linalg.norm(n) > 1e-9:
                n = uni(n); [R.chispita(m, p + n*l*(.016 + .004*l), n*l, az.uniform(.012, .030), 'Brillo' if j % 2 else 'Chispa', col=R.G0 if j % 2 else R.O0) for l in (1, -1)]
    ESTELAS['EstelaA'] = estela(m, e, ine, 'EstelaA', T_(_plumazo(), T_PLU), .325, .545, al(-1.09, -.36), 10, 1.0, mat='Pelo', mat2='Magia', dura=.24, cols=(R.V3, R.V0), adorno=noche)
    ESTELAS['EstelaB'] = estela(m, e, ine, 'EstelaB', T_(_murci(), T_MUR), .53, .74, al(-1.09, -.40), 9, .95, mat='Pelo', mat2='Magia', dura=.24, cols=(R.V3, R.V0), adorno=noche)
def clips(e, R):
    E_['e'] = e; II, GG, PG = ('I', 'I'), ('G', 'G'), ('I', 'G'); import buho_hechicero_aire as aire_
    return [('Idle_loop', T_IDLE, p_idle, None, 30, 'I'), ('Guardia_loop', T_GUA, p_guardia, None, 30, 'G'), ('Vigilar_loop', T_VIG, p_vigilar, None, 30, 'I'), ('Leer', T_LEE, _leer(), fx_leer, 30, II), ('Dormitar', T_DOR, _dormitar(), fx_dormitar, 30, II), ('Escribir', T_ESC, _escribir(), fx_escribir, 30, II), ('Encender_vela', T_VEL, _vela(), fx_vela, 30, II), ('Acicalarse', T_ACI, _acicalar(), fx_acicalar, 30, II),
            ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 60, '-'), ('Volar_loop', T_VUE, p_volar, fx_volar, 30, '-'), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 30, PG),
            ('Plumazo', T_PLU, _plumazo(), fx_plumazo, 60, GG), ('Aletazo', T_ALE, _aletazo(), fx_aletazo, 60, GG), ('Luna', T_LUN, _luna(), fx_luna, 60, GG), ('Tres_lunas', T_TRE, _tres(), fx_tres, 30, GG), ('Murcielagos', T_MUR, _murci(), fx_murci, 30, GG), ('Mordisco', T_MOR, _mordisco(), fx_mordisco, 60, GG), ('Paginas', T_PAG, _paginas(), fx_paginas, 30, GG), ('Picada', T_PIC, _picada(), fx_picada, 30, GG), ('Eclipse', T_ECL, _eclipse(), fx_eclipse, 30, GG),
            ('Parada', T_PAR, _parada(), fx_parada, 30, GG), ('Desaparecer', T_DES, _desaparecer(), fx_desaparecer, 30, ('G', '-')), ('Aparecer', T_APA, _aparecer(), fx_aparecer, 30, ('-', 'I')), ('Enfurecerse', T_FUR, _furia(), fx_furia, 30, GG), ('Impacto', T_IMP, _impacto(), fx_impacto, 60, GG), ('Impacto_fuerte', T_FUE, _fuerte(), fx_fuerte, 30, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II), ('Muerte', T_MUE, _muerte(), fx_muerte, 30, ('G', '-')), ('Derrotado_loop', T_DER, p_derrotado, fx_derrotado, 30, '-')] + aire_.clips_aire(e, R)

_G = {}
def _hornea(nombres):
    """Un puñado de clips, en su propio proceso: devuelve lo horneado para juntarlo."""
    m, R, escala, base = _G['m'], _G['R'], _G['escala'], _G['base']; e = esqueleto(m, R); L = {q[0]: q for q in clips(e, R)}; ine = inercia(m, e, R); out = []
    for n in nombres:
        _, T, f, fx, fps, va = L[n]; z = hornear(m, e, ine, n, T, (lambda t: {**f(t), 'tic': np.array([t, T])}), fps, fx, escala, sale=base.get(va[0]), llega=base.get(va[-1])); out.append((n, T, z, fps))
    return out
def animar(m, R, escala, solo=None):
    e = esqueleto(m, R); E_['e'] = e
    if solo is None or {'Plumazo', 'Murcielagos'} & set(solo): estelas(m, e, inercia(m, e, R)); e = esqueleto(m, R)
    if solo is None or 'Rasante' in solo: import buho_hechicero_aire as aire_; E_['e'] = e; aire_.estelas_aire(m, e, inercia(m, e, R)); e = esqueleto(m, R)
    todos = [(q[0], q[1]) for q in clips(e, R)]; _G.update(m=m, R=R, escala=escala, base={}); R0 = {n: z for n, T, z, fps in _hornea(['Idle_loop', 'Guardia_loop', 'Flotar_loop'])}; ine = inercia(m, e, R)
    for n, z in R0.items(): _G['base'][n[0]] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in z[0].items() if k in ine.sueltas}
    m.clips.clear(); falta = [(n, T) for n, T in todos if solo is None or n in solo or n in R0]; g = [[], []]; w = [0, 0]
    for n, T in sorted(falta, key=lambda q: -q[1]): i = w.index(min(w)); g[i].append(n); w[i] += T + (1.2 if not n.endswith('_loop') else 4.0)
    with multiprocessing.get_context('fork').Pool(2) as po: H = {n: (T, z, fps) for L in po.map(_hornea, [q for q in g if q]) for n, T, z, fps in L}
    for n, T in falta: T, z, fps = H[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e
